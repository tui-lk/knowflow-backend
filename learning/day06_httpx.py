import httpx

r=httpx.get("http://127.0.0.1:8000/sum",params={"a":1,"b":2})
print(r.status_code,r.json())

r=httpx.post("http://127.0.0.1:8000/checkout",json={"customer":"张三","items":[{"name":"键盘","price":199,"qty":2}]})
print(r.status_code,r.json())

r = httpx.post("http://127.0.0.1:8000/checkout",json={"customer": "张三", "items": []})
print(r.status_code,r.json())