from fastapi import FastAPI
from pydantic import BaseModel
from pydantic import Field
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi import HTTPException
from dotenv import load_dotenv
import os
import httpx


load_dotenv()
DEEPSEEK_KEY=os.getenv("DEEPSEEK_API_KEY")

app = FastAPI()

def loc_to_str(loc):
    out = ""
    for p in loc:
        if p == "body":
            continue
        if isinstance(p, int):
            out += f"[{p}]"
        else:
            out += ("." if out else "") + str(p)
    return out

@app.exception_handler(RequestValidationError)
async def on_validation_error(request:Request,exc:RequestValidationError):
    errors = []
    for e in exc.errors():
        errors.append({
            "field":loc_to_str(e["loc"]),
            "type":e["type"],
            "reason":e["msg"]
        })
    return JSONResponse(status_code=422,content={"ok":False,"msg":"参数校验失败","errors":errors})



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

class Order(BaseModel):
    item_name:str = Field(min_length=2,max_length=20,description="商品名")
    unit_price:float = Field(gt=0,le=99999,description="单价")
    quantity:int = Field(ge=1,le=999,default=1,description="数量")
    note:str | None = Field(max_length=50,default=None)

class OrderOut(BaseModel):
    item_name:str
    total:float
    note:str | None = None

class Item(BaseModel):
    name: str = Field(min_length=1, max_length=20)
    price: float = Field(gt=0, le=99999)
    qty: int = Field(default=1, ge=1, le=99)

class Cart(BaseModel):
    customer: str = Field(min_length=1, max_length=20)
    items: list[Item] = Field(min_length=1)

class CheckOut(BaseModel):
    total:float
    pieces:int

class AskIn(BaseModel):
    question:str = Field(min_length=1,max_length=500)

class AskOut(BaseModel):
    answer:str


@app.post("/echo2")
def echo2(data:EchoRequest):
    d = data.model_dump()
    return {"you_sent":d,"count":len(d)}

@app.post("/order",response_model=OrderOut)
def order(data:Order):
    d = data.model_dump()
    return {"total":data.unit_price * data.quantity,
            "item_name":data.item_name,
            "internal_code": "SECRET-42"}

@app.post("/checkout", status_code=201,response_model=CheckOut)
def checkout(cart: Cart):
    total = sum(i.price * i.qty for i in cart.items)
    pieces = sum(i.qty for i in cart.items)
    return {"total": total, "pieces": pieces}

@app.post("/ask",response_model=AskOut)
def ask_ai(data:AskIn):
    r=httpx.post(
            "https://api.deepseek.com/chat/completions",
            headers = {"Authorization":f"Bearer {DEEPSEEK_KEY}"},
            json = {"model":"deepseek-chat",
                    "messages":[
                        {"role":"system","content":"你是一个简洁的中文助手,回答不超过三句话"},
                        {"role":"user","content":data.question},],
                "temperature":0.3,
                "stream":False,
                },
                timeout=60
            )
    if r.status_code !=200:
        print("上游出错",r.status_code,r.text)
        raise HTTPException(status_code=502,detail="模型服务暂时不可用")
    return {"answer":r.json()["choices"][0]["message"]["content"]}