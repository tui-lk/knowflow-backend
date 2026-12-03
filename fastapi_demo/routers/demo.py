from fastapi import APIRouter
from models.order import EchoRequest

router = APIRouter()

@router.get("/")
def read_root():
    return {"message":"hello","day":"04"}

@router.get("/hello/{name}")
def hello(name:str):
    return {"hello":name}

@router.post("/echo")
def echo(data:dict):
    return {"you_sent":data,"count":len(data)}

@router.get("/sum")
def add(a:int,b:int):
    return {"a":a,"b":b,"sum":a+b}

@router.post("/echo2")
def echo2(data:EchoRequest):
    d = data.model_dump()
    return {"you_sent":d,"count":len(d)}
