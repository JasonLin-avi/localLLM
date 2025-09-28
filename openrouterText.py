from openai import OpenAI
from dotenv import load_dotenv
load_dotenv() # 執行後，.env 裡的內容才被加到 os.environ 裡
import os



client = OpenAI(
  base_url="https://openrouter.ai/api/v1",
  api_key=os.environ['api_key_0927'],
)

completion = client.chat.completions.create(
  extra_headers={
    "HTTP-Referer": "<YOUR_SITE_URL>", # Optional. Site URL for rankings on openrouter.ai.
    "X-Title": "<YOUR_SITE_NAME>", # Optional. Site title for rankings on openrouter.ai.
  },
  model="openai/gpt-oss-20b:free",
  messages=[
    {
      "role": "user",
      "content": "What is the meaning of life?"
    }
  ]
)

print(completion.choices[0].message.content)
