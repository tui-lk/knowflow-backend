import asyncio
import time

import httpx

URL = "http://127.0.0.1:8022/ask"
QUESTION = "用一句话介绍 Python 是什么"


async def one(client):
    r = await client.post(URL, json={"question": QUESTION}, timeout=120)
    return r.status_code


async def main():
    async with httpx.AsyncClient(trust_env=False) as client:
        start = time.perf_counter()
        codes = await asyncio.gather(*[one(client) for _ in range(3)])
        cost = time.perf_counter() - start
        print("状态码", codes)
        print(f"3 个并发，总耗时 {cost:.1f} 秒")


asyncio.run(main())