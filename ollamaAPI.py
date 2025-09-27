from openai import OpenAI

client = OpenAI(
    base_url='http://host.docker.internal:11434/v1',  # 指定本地 Ollama API
    api_key='ollama'  # 這個 API Key 只是占位符，不會真正驗證
)

response = client.chat.completions.create(
    model="llama3",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello!"},
    ]
)

print(response.choices[0].message.content)
