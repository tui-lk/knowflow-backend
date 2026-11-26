counts={
    "python":10,
    "go":4,
    "java":7    
}
print(counts.items())
print(sorted(counts.items(),key =lambda x:x[1]))