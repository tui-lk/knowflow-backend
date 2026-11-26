counts = {
    "python":3,
    "ai":5,
    "rag":2,
    "llm":5,
    "api":1,
}
top3=sorted(counts.items(),key = lambda x:x)
print(top3)