from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from schemas.products import ProductUpdate, ProductCreate, ProductResponse
from services import product_service
from core.dependencies import get_current_admin

router = APIRouter(prefix="/product", tags=["Products"])

@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(product_data: ProductCreate, db: Session = Depends(get_db), current_admin = Depends(get_current_admin)):
    return product_service.create_product(db, product_data)

@router.get("/{product_id}", response_model=ProductResponse, status_code=status.HTTP_200_OK)
def get_product_by_id(product_id: int, db: Session = Depends(get_db)):
    try: 
        return product_service.get_product_by_id(db, product_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))

@router.get("/", response_model=list[ProductResponse], status_code=status.HTTP_200_OK)
def get_all_products(db: Session = Depends(get_db)):
    return product_service.get_all_products(db)

@router.post("/{product_id}", response_model=ProductUpdate, status_code=status.HTTP_200_OK)
def update_product(product_id: int, product_data: ProductUpdate, db: Session = Depends(get_db), current_admin = Depends(get_current_admin)):
    try:
        return product_service.update_product(db, product_id, product_data)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))

@router.delete("/{product_id}", status_code=status.HTTP_200_OK)
def delete_product(product_id: int, db: Session = Depends(get_db), current_admin = Depends(get_current_admin)):
    try:
        return product_service.delete_product(db, product_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))

