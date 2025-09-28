# pip install langchain langchain-openai langchain-anthropic langchain-google-vertexai
import os
from dotenv import load_dotenv
load_dotenv() # 執行後，.env 裡的內容才被加到 os.environ 裡
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage

# Initialize ChatOpenAI
# Set openai_api_base to your Ollama API endpoint
# api_key is still a placeholder for Ollama
chat_model = init_chat_model(
    openai_api_base='https://openrouter.ai/api/v1',
    api_key=os.environ['api_key_0927'],
    model_provider="openai",
    model="openai/gpt-oss-20b:free", # Specify the model name
)

# Create messages using LangChain's message types
messages = [
    SystemMessage(content="You are a helpful assistant."),
    HumanMessage(content="Hello!"),
]

# Invoke the chat model
response = chat_model.invoke(messages)

# Print the response content
print(response.content)