import httpx
from fastapi import HTTPException
from core.config import DEEPSEEK_KEY


def ask_deepseek(question:str) -> str:
    r=httpx.post(
            "https://api.deepseek.com/chat/completions",
            headers = {"Authorization":f"Bearer {DEEPSEEK_KEY}"},
            json = {"model":"deepseek-chat",
                    "messages":[
                        {"role":"system","content":"你是一个简洁的中文助手,回答不超过三句话"},
                        {"role":"user","content":question},],
                "temperature":0.3,
                "stream":False,
                },
                timeout=60
            )
    if r.status_code !=200:
        print("上游出错",r.status_code,r.text)
        raise HTTPException(status_code=502,detail="模型服务暂时不可用")
    return r.json()["choices"][0]["message"]["content"]