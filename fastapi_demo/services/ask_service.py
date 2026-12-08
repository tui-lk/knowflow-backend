"""调用 DeepSeek:全部异步。"""

import httpx
from fastapi import HTTPException

from core.config import DEEPSEEK_KEY

API_URL = "https://api.deepseek.com/chat/completions"
SYSTEM_PROMPT = "你是一个简洁的中文助手,回答不超过三句话"


async def ask_chat(messages: list[dict]) -> str:
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(
            API_URL,
            headers={"Authorization": f"Bearer {DEEPSEEK_KEY}"},
            json={
                "model": "deepseek-chat",
                "messages": messages,
                "temperature": 0.3,
                "stream": False,
            },
        )
    if r.status_code != 200:
        print("上游出错", r.status_code, r.text)
        raise HTTPException(status_code=502, detail="模型服务暂时不可用")
    return r.json()["choices"][0]["message"]["content"]


async def ask_deepseek(question: str) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]
    return await ask_chat(messages)