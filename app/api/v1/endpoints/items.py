
from fastapi import APIRouter, Request, HTTPException
from app.core.odata import apply_odata_like

router = APIRouter()

# Dataset demo
ITEMS = [
    {"id": 1, "name": "Pro Keyboard", "price": 120.0, "stock": 15, "is_active": True},
    {"id": 2, "name": "Basic Keyboard", "price": 35.5, "stock": 50, "is_active": True},
    {"id": 3, "name": "Pro Mouse", "price": 80.0, "stock": 25, "is_active": True},
    {"id": 4, "name": "Old Mouse", "price": 10.0, "stock": 0, "is_active": False},
    {"id": 5, "name": "Monitor 27", "price": 240.0, "stock": 7, "is_active": True},
]

@router.get("/items")
def list_items(request: Request):
    try:
        q = dict(request.query_params)
        data = apply_odata_like(ITEMS, q)
        return {"count": len(data), "data": data}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
