from fastapi import FastAPI
from routers.auth import router as app_router
from routers import products
from routers import cart
from routers import orders
from routers import payments

app = FastAPI(title="E-Commerce Platform")

app.include_router(app_router)
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(payments.router)

@app.get("/")
def root():
    return {"message" : "e-commerce app is running"}