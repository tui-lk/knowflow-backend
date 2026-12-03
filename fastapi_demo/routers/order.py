from fastapi import APIRouter
from models.order import Order, OrderOut, Cart, CheckOut

router = APIRouter()

@router.post("/order",response_model=OrderOut)
def order(data:Order):
    return {"total":data.unit_price * data.quantity,
            "item_name":data.item_name,}

@router.post("/checkout", status_code=201,response_model=CheckOut)
def checkout(cart: Cart):
    total = sum(i.price * i.qty for i in cart.items)
    pieces = sum(i.qty for i in cart.items)
    return {"total": total, "pieces": pieces}
