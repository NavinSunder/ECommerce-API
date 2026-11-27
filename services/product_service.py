from sqlalchemy.orm import Session
from repositories import product_repository
from schemas.products import ProductCreate, ProductUpdate
from models.products import Products

def create_product(db: Session, product_data: ProductCreate):
    return product_repository.create_product(db, product_data)

def get_user_by_id(db: Session, product_id: int):
    product = product_repository.get_product_by_id(db, product_id)

    if product is None:
        raise ValueError("product not found")

    return product

def get_all_products(db: Session):
    return product_repository.get_all_products(db)

def update_product(db: Session, product_id: int, product_data: ProductUpdate):
    product = product_repository.get_product_by_id(db, product_id)

    if product is None:
        raise ValueError("product not found")

    return product_repository.update_products(db, product, product_data)

def delete_product(db: Session, product_id: int, product_data: ProductUpdate):
    product = product_repository.get_product_by_id(db, product_id)

    if product is None:
        raise ValueError("product not found")

    product_repository.delete_product(db, product)

    return {"message": "product deleted successfully"}