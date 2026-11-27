from sqlalchemy.orm import Session
from models.products import Products
from schemas.products import ProductCreate, ProductResponse, ProductUpdate


def create_product(db: Session, product_data: ProductCreate) -> Products:
    new_product = Products(
        name = product_data.name,
        description = product_data.description,
        price = product_data.price,
        quantity = product_data.quantity,
        category = product_data.category,
        is_available = product_data.is_available
    )

    db.add(product_data)
    db.commit()
    db.refresh(product_data)

def get_product_by_id(db:Session, product_id: int) -> Products | None:
    return db.query(Products).filter(Products.id == product_id).first()

def get_all_products(db: Session) -> list[Products]:
    return db.query(Products).all()

def update_products(db:Session, product: Products, product_data: ProductUpdate) -> Products:
    update_data = product_data.model_dump(exclude_unset=True)   

    for key, value in update_data.items():
        setattr(product, key, value)

    db.commit()
    db.refresh(product)

    return product

def delete_product(db: Session, product: Products) -> None:
    db.delete(product)
    db.commit()

