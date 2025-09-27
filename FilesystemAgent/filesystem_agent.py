from typing import Type, Optional, Dict, Any
from langchain.tools import BaseTool
from langchain.agents import AgentType, initialize_agent
from langchain.chat_models import init_chat_model
from langchain.memory import ConversationBufferMemory
from pydantic import BaseModel, Field
import json
from filesystem import FileSystem

# 1. 為工具定義輸入參數的 Pydantic 模型
class FileSystemToolInput(BaseModel):
    """輸入到 FileSystemTool 的參數模型"""
    action: str = Field(
        description="檔案系統操作類型，必須是 'read', 'list_files', 'write', 'move' 或 'delete'。"
    )
    path: str = Field(description="目標檔案或目錄的路徑。")
    content: Optional[str] = Field(
        default=None, description="當 'action' 為 'write' 時，要寫入的內容。"
    )
    dest: Optional[str] = Field(
        default=None, description="當 'action' 為 'move' 時，目標路徑。"
    )
    recursive: Optional[bool] = Field(
        default=False, description="當 'action' 為 'list_files' 時，是否遞迴列出。"
    )

class FileSystemTool(BaseTool):
    """LangChain Tool 包裝器，提供檔案系統操作功能"""

    name: str = "file_system_operations"
    # 2. 簡化 description，只描述功能
    description: str = """
    當你需要對檔案系統執行讀取、列出、寫入、移動或刪除檔案/目錄等操作時使用此工具。
    """
    # 3. 定義 args_schema
    args_schema: Type[BaseModel] = FileSystemToolInput

    def _run(self, action: str, path: str, content: Optional[str] = None, dest: Optional[str] = None, recursive: Optional[bool] = False, **kwargs) -> str:
        """執行工具的主要方法，直接接收 Pydantic 模型解析後的參數"""
        try:
            if action == "read":
                result = FileSystem.read_file(path)
                return result if result is not None else "讀取檔案失敗或檔案不存在"
            elif action == "list_files":
                files = FileSystem.list_files(path, recursive)
                return "\n".join(files) if files else "列出檔案失敗或路徑不存在"
            elif action == "write":
                if content is None:
                    return "寫入操作需要提供 'content' 參數。"
                success = FileSystem.write_file(path, content)
                return "寫入成功" if success else "寫入失敗"
            elif action == "move":
                if dest is None:
                    return "移動操作需要提供 'dest' 參數 (目標路徑)。"
                success = FileSystem.move_file(path, dest)
                return "移動成功" if success else "移動失敗"
            elif action == "delete":
                success = FileSystem.delete_file(path)
                return "刪除成功" if success else "刪除失敗"
            else:
                return f"不支援的操作: {action}"
        except Exception as e:
            return f"執行錯誤: {str(e)}"

    async def _arun(self, action: str, path: str, content: Optional[str] = None, dest: Optional[str] = None, recursive: Optional[bool] = False, **kwargs) -> str:
        """非同步執行方法"""
        # 在此範例中我們仍不支援非同步，保持原樣
        raise NotImplementedError("不支援非同步操作")

class FileSystemAgent:
    """檔案系統操作 Agent 主類別"""

    def __init__(self, openai_api_key: str):
        """初始化 Agent

        Args:
            openai_api_key: OpenAI API 金鑰
        """
        self.llm = init_chat_model(
            openai_api_base='https://openrouter.ai/api/v1',
            api_key=openai_api_key,
            model_provider="openai",
            model="qwen/qwen2.5-vl-72b-instruct:free", # 注意：此模型可能不是最佳選擇，請根據實際測試調整
            temperature=0
        )

        # 初始化記憶體
        self.memory = ConversationBufferMemory(memory_key="chat_history")

        # 初始化工具
        self.tools = [FileSystemTool()]

        # 初始化 Agent (使用新的工具調用方式)
        self.agent = initialize_agent(
            tools=self.tools,
            llm=self.llm,
            agent=AgentType.STRUCTURED_CHAT_ZERO_SHOT_REACT_DESCRIPTION,
            verbose=True,
            handle_parsing_errors=True,
            memory=self.memory
        )

    def run(self, instruction: str) -> str:
        """執行自然語言指令

        Args:
            instruction: 自然語言指令

        Returns:
            執行結果
        """
        try:
            # 直接傳遞自然語言指令，讓LLM根據工具描述生成參數
            print(f"\n--- Running Agent with Instruction: '{instruction}' ---")
            response = self.agent.invoke({"input": instruction})
            return response["output"]
        except Exception as e:
            return f"執行錯誤: {str(e)}"

# 使用範例：
if __name__ == "__main__":
    # 請替換為您的實際 API 金鑰
    # import os
    # openai_api_key = os.getenv("OPENROUTER_API_KEY") 
    # 或者直接設定
    openai_api_key = "sk-..." # 請替換為您的 OpenRouter 或 OpenAI API 金鑰

    if not openai_api_key:
        print("請設定 OPENROUTER_API_KEY 或直接在程式碼中設定 openai_api_key。")
    else:
        agent = FileSystemAgent(openai_api_key=openai_api_key)

        print("\n--- 測試指令：讀取檔案 ---")
        result = agent.run("讀取 test.txt 檔案的內容。")
        print(f"\nAgent 執行結果: {result}")

        print("\n--- 測試指令：寫入檔案 ---")
        result = agent.run("在 new_file.txt 中寫入內容 '這是一個新的檔案。'")
        print(f"\nAgent 執行結果: {result}")

        print("\n--- 測試指令：列出根目錄檔案 ---")
        result = agent.run("列出根目錄 '/' 下的所有檔案。")
        print(f"\nAgent 執行結果: {result}")

        print("\n--- 測試指令：移動檔案 ---")
        result = agent.run("將 original.txt 移動到 backup/original.txt。")
        print(f"\nAgent 執行結果: {result}")

        print("\n--- 測試指令：刪除檔案 ---")
        result = agent.run("刪除 temp.log。")
        print(f"\nAgent 執行結果: {result}")