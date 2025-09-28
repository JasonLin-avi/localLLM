from openai import OpenAI
from dotenv import load_dotenv
load_dotenv() # 執行後，.env 裡的內容才被加到 os.environ 裡
import os

client = OpenAI(api_key=os.environ['api_key_0927'],
                base_url='https://openrouter.ai/api/v1')

# 設定 API 金鑰和 OpenRouter 的 API 端點
#openai.api_key = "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"
#openai.base_url = "https://openrouter.ai/api/v1"

Messages = []
Messages.append( {"role": "system", "content": 'You are an AI assistant named Jordan.'} )
while True:
    userinput = input(">>")
    if userinput == 'quit':
        break
    Messages.append( {"role": "user", "content": userinput} )
    # 發送聊天請求
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b:free",
        messages=Messages,
        #max_tokens=100,
    )

    # 輸出回應內容
    print(response.choices[0].message.content)
    Messages.append( {"role": "assistant", "content": response.choices[0].message.content} )
