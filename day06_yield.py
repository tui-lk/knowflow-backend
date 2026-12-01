def countdown(n):
    for i in range(n,0,-1):
        yield (i)

def stream_text(text):
    for char1 in text:
        yield char1

def chunks(text,size):
    for i in range(0,len(text),size):
        yield(text[i:i+size])

numbers=countdown(5)
chars=stream_text("hello,world")
chunk=chunks("abcdefg", 3)

for x in numbers:
    print (x)

print("------------")

for i in chars:
    print (i)

print("------------")

for a in chunk:
    print (a)

print("------------")

print(list(list(chunk)))
print("------------")
print(countdown(3))