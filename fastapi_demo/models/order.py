from pydantic import BaseModel,Field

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
    note:str | None = Field(default=None)

class Item(BaseModel):
    name:str = Field(min_length=1,max_length=20)
    price:float = Field(gt=0,le=99999)
    qty:int = Field(default=1,ge=1,le=99)

class Cart(BaseModel):
    customer:str = Field(min_length=1,max_length=20)
    items: list[Item] = Field(min_length=1)

class CheckOut(BaseModel):
    total:float 
    pieces:int
