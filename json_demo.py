import json
data = {
    "name": "乐琪",
    "age": 18,
    "skills":["Python","RAG"],
    "active": True
}
print(json.dumps(data))
print(json.dumps(data,ensure_ascii=False))
text=json.dumps(data,ensure_ascii=False)
back=json.loads(text)
print(back)
print(type(back))
with open("demo.json","w",encoding="utf-8")as f:
    json.dump(data,f,ensure_ascii=False,indent=2)

with open("demo.json","r",encoding="utf-8")as f:
    loaded=json.load(f)
print(loaded)
print(back==data)