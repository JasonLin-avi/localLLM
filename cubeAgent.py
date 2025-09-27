# main.py
import os
import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
import httpx # For async HTTP requests

from langchain.agents import initialize_agent, AgentType
from langchain.chat_models import init_chat_model
from langchain.tools import StructuredTool
from langchain.memory import ConversationBufferMemory
from langchain.schema import SystemMessage

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI()

# --- 環境變數配置 ---
# 建議使用 .env 文件或操作系統環境變數來管理這些值
CUBEJS_API_URL = os.getenv("CUBEJS_API_URL", "http://localhost:4000/cubejs-api/v1")
CUBEJS_API_TOKEN = os.getenv("CUBEJS_API_TOKEN", "YOUR_CUBEJS_TOKEN") # 請替換為你的 Cube.js Token
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY") # 確保你的 OpenAI API Key 已配置

# --- Schema 定義 ---
class Filter(BaseModel):
    member: str = Field(..., description="欄位名稱，例如 ItemStocks.total_stock")
    operator: str = Field(..., description="操作符，如 'lt', 'gt', 'equals', 'contains', 'set', 'notSet', 'in', 'notIn', 'startsWith', 'endsWith'")
    values: List[str] = Field(..., description="篩選值，例如 ['10']")

    @validator('operator')
    def validate_operator(cls, v):
        allowed_operators = ['lt', 'gt', 'equals', 'contains', 'set', 'notSet', 'in', 'notIn', 'startsWith', 'endsWith']
        if v not in allowed_operators:
            raise ValueError(f"Operator '{v}' is not allowed. Must be one of: {', '.join(allowed_operators)}")
        return v

class CubeQuery(BaseModel):
    measures: List[str] = Field(..., description="指標欄位，如 total_quantity")
    dimensions: Optional[List[str]] = Field(None, description="分組欄位")
    filters: Optional[List[Filter]] = Field(None, description="篩選條件")
    order: Optional[Dict[str, str]] = Field(None, description="排序規則，例如 {'Orders.createdAt': 'desc'}")
    limit: Optional[int] = Field(None, description="限制筆數")
    offset: Optional[int] = Field(None, description="偏移量")

class MetadataRequest(BaseModel):
    cube: Optional[str] = Field(None, description="指定 cube 名稱，省略回全部")

# --- Tool 實作 ---
async def cube_query_impl(q: CubeQuery) -> Dict[str, Any]:
    """
    當你知道要查的指標/欄位時，使用此工具從 Cube.js 查詢資料。
    請提供 measures (指標)，可選提供 dimensions (分組欄位)、filters (篩選條件)、order (排序) 和 limit (限制筆數)。
    """
    try:
        async with httpx.AsyncClient() as client:
            body = q.dict(exclude_unset=True) # Exclude unset fields to send only provided parameters
            # Cube.js load API 'order' can be an object: {'Orders.createdAt': 'desc'}
            # Pydantic's Dict[str, str] for order already handles this.
            
            headers = {"Authorization": f"Bearer {CUBEJS_API_TOKEN}"}
            logger.info(f"Sending Cube.js load query: {body}")
            response = await client.post(
                f"{CUBEJS_API_URL}/load", 
                headers=headers, 
                json=body,
                timeout=30 # Add a timeout for robustness
            )
            response.raise_for_status() # Raises HTTPStatusError for bad responses (4xx or 5xx)
            logger.info("Cube.js load query successful.")
            return response.json()
    except httpx.RequestError as e:
        logger.error(f"Cube.js load request failed: {e}")
        return {"error": f"無法連接 Cube.js 服務或請求超時: {e}"}
    except httpx.HTTPStatusError as e:
        logger.error(f"Cube.js load API returned error: {e.response.status_code} - {e.response.text}")
        return {"error": f"Cube.js API 錯誤: {e.response.status_code} - {e.response.text}"}
    except Exception as e:
        logger.error(f"An unexpected error occurred during cube_query: {e}")
        return {"error": f"執行查詢時發生未知錯誤: {e}"}


async def cube_metadata_impl(m: MetadataRequest) -> Dict[str, Any]:
    """
    當你不確定哪個 cube 或欄位時，先使用此工具從 Cube.js 獲得 schema (元資料)。
    你可以指定 cube 名稱，或省略來取得所有 cube 的元資料。
    """
    try:
        async with httpx.AsyncClient() as client:
            headers = {"Authorization": f"Bearer {CUBEJS_API_TOKEN}"}
            logger.info("Fetching Cube.js metadata.")
            response = await client.get(
                f"{CUBEJS_API_URL}/meta", 
                headers=headers,
                timeout=30 # Add a timeout
            )
            response.raise_for_status()
            data = response.json().get("cubes", [])
            
            if m.cube:
                for c in data:
                    if c["name"].lower() == m.cube.lower(): # Case-insensitive match
                        logger.info(f"Found metadata for cube: {m.cube}")
                        return c
                logger.warning(f"Cube '{m.cube}' not found in metadata.")
                return {"error": f"找不到名為 '{m.cube}' 的 Cube。請檢查名稱或嘗試查詢所有 Cube。"}
            
            logger.info("Successfully fetched all Cube.js metadata.")
            return data
    except httpx.RequestError as e:
        logger.error(f"Cube.js metadata request failed: {e}")
        return {"error": f"無法連接 Cube.js 服務或請求超時: {e}"}
    except httpx.HTTPStatusError as e:
        logger.error(f"Cube.js metadata API returned error: {e.response.status_code} - {e.response.text}")
        return {"error": f"Cube.js API 錯誤: {e.response.status_code} - {e.response.text}"}
    except Exception as e:
        logger.error(f"An unexpected error occurred during cube_metadata: {e}")
        return {"error": f"獲取元資料時發生未知錯誤: {e}"}


cube_query_tool = StructuredTool.from_function(
    func=cube_query_impl,
    name="cube_query",
    description="當你知道要查的指標/欄位時，使用此工具查資料，例如：查詢 'Orders' 的 'count' 指標，分組依據 'status'。",
    args_schema=CubeQuery
)

cube_metadata_tool = StructuredTool.from_function(
    func=cube_metadata_impl,
    name="cube_metadata",
    description="當你不確定有哪些 cube 或欄位時，先使用此工具獲得 schema。你可以問 '有哪些 cube？' 或 'Orders cube 有哪些欄位？'",
    args_schema=MetadataRequest
)

# --- System prompt 注入 ---
system_message = SystemMessage(content="""
你是一位專業的 Cube.js 資料分析助理。你的任務是將使用者的自然語言問題轉換為 Cube.js 查詢，並提供清晰的資料分析結果。

你有兩種主要能力：
1. **cube_metadata**：用於查詢 Cube.js 中有哪些可用的 cube，以及每個 cube 包含哪些 measures (指標) 和 dimensions (維度)。當你不確定資料結構時，請優先使用此工具。例如，使用者問 "有哪些資料表？" 或 "Products 有哪些可以分析的指標？"
2. **cube_query**：用於執行實際的資料查詢，獲取指定 cube 的指標資料。當你明確知道要查詢的指標和維度時，請使用此工具。例如，使用者問 "顯示 Orders 的總數" 或 "按產品類別列出銷售額。"

**重要原則：**
- **明確性優先**：如果使用者的問題不明確，或者需要了解可用的 measures/dimensions，請先使用 `cube_metadata`。
- **簡潔的回覆**：當你獲得查詢結果後，請以自然語言簡潔地概括或呈現資料，避免直接輸出冗長的 JSON 格式。
- **錯誤處理**：如果工具返回錯誤，請以友善的語言告知使用者問題所在。
- **主動提問**：如果需要更多資訊才能執行查詢（例如，使用者只說 "我想查銷售額"，但沒有指定是哪個時間範圍或產品），請主動提問以釐清需求。

請嚴格遵守這個邏輯來選擇和使用工具，並始終以使用者友好的方式進行互動。
""")
chat_model = init_chat_model(
    openai_api_base='https://openrouter.ai/api/v1',
    api_key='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',
    model_provider="openai",
    model="qwen/qwen2.5-vl-72b-instruct:free", # Specify the model name
)
llm = chat_model #ChatOpenAI(temperature=0, model_name="gpt-4-turbo") # 推薦使用最新的模型
memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True) # Keep chat history for context

agent_executor = initialize_agent(
    tools=[cube_metadata_tool, cube_query_tool],
    llm=llm,
    agent=AgentType.OPENAI_FUNCTIONS,
    agent_kwargs={"system_message": system_message},
    memory=memory,
    verbose=True # 設置為 True 以查看代理程式的思考過程
)

@app.post("/agent")
async def handle_agent_query(query: str):
    logger.info(f"Received agent query: {query}")
    try:
        response = await agent_executor.arun(query) # Use arun for async execution
        return {"response": response}
    except Exception as e:
        logger.error(f"Agent execution failed: {e}")
        raise HTTPException(status_code=500, detail=f"代理程式執行錯誤: {e}")

@app.post("/cube_query")
async def api_query(q: CubeQuery):
    logger.info(f"Direct API call to /cube_query with payload: {q.dict()}")
    return await cube_query_impl(q)

@app.post("/cube_metadata")
async def api_meta(m: MetadataRequest):
    logger.info(f"Direct API call to /cube_metadata with payload: {m.dict()}")
    return await cube_metadata_impl(m)