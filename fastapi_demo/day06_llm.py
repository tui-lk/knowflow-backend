import os
import httpx
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("DEEPSEEK_API_KEY")
print("key 读到了吗:","是"if key else "否")
print("前八位:",key[:8]if key else "-")

def ask(question):
    r=httpx.post("https://api.deepseek.com/chat/completions",
                headers={"Authorization":f"Bearer {key}"},
                json={"model":"deepseek-chat",
                    "messages":[{"role":"user","content":question}],
                    "stream":False},
                timeout=30
                )
    print("状态码:",r.status_code)
    if r.status_code !=200:
        print("出错了:",r.text)
        return None
    data=r.json()
    print("token用量:",data["usage"])
    return data["choices"][0]["message"]["content"]

print(ask("用一句话解释什么是API"))