from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="商业应用API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/products")
def get_products():
    return [
        {"id": 1, "name": "产品1", "price": 99.99},
        {"id": 2, "name": "产品2", "price": 149.99}
    ]

@app.post("/api/orders")
def create_order(order_data: dict):
    return {"message": "订单创建成功", "order_id": 12345}