from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

@app.get("/")
def read_root():
    return {"message":"hello","day":"04"}

@app.get("/hello/{name}")
def hello(name:str):
    return {"hello":name}

@app.post("/echo")
def echo(data:dict):
    return {"you_sent":data,"count":len(data)}

@app.get("/sum")
def add(a:int,b:int):
    return {"a":a,"b":b,"sum":a+b}

class EchoRequest(BaseModel):
    a:int
    b:str 
    c:bool = True

@app.post("/echo2")
def echo2(data:EchoRequest):
    d = data.model_dump()
    return {"you_sent":d,"count":len(d)}
