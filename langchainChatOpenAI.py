# pip install langchain langchain-openai langchain-anthropic langchain-google-vertexai
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage

# Initialize ChatOpenAI
# Set openai_api_base to your Ollama API endpoint
# api_key is still a placeholder for Ollama
chat_model = init_chat_model(
    openai_api_base='https://openrouter.ai/api/v1',
    api_key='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',
    model_provider="openai",
    model="qwen/qwen2.5-vl-72b-instruct:free", # Specify the model name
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