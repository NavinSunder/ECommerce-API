from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from core.dependencies import get_current_user
from services import cart_service
from schemas.cart import CartItemUpdate, CartResponse, CartItemCreate, CartItemResponse

router = APIRouter(prefix="/cart", tags=["Cart"])

@router.get("/", response_model=CartResponse, status_code=status.HTTP_200_OK)
def get_cart(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return cart_service.get_user_cart(db, current_user.id)

    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=str(error))


@router.post("/items", response_model=CartItemResponse, status_code=status.HTTP_201_CREATED)
def add_cart_item(item: CartItemCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return cart_service.add_to_cart(
            db=db,
            user_id=current_user.id,
            product_id=item.product_id,
            quantity=item.quantity
        )

    except ValueError as error:
        message = str(error)
        if message == "Product not found":
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=message)

        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=message)

# this is to add products based on the ids, like items 1, items 2, ...
# patch is used to update the field and replace the whole object
@router.patch("/items/{product_id}",response_model=CartItemResponse,status_code=status.HTTP_200_OK)
def update_cart_item(product_id: int, item: CartItemUpdate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return cart_service.update_cart_quantity(
            db=db,
            user_id=current_user.id,
            product_id=product_id,
            quantity=item.quantity
        )

    except ValueError as error:
        message = str(error)

        if message in ["Product not found"]:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=message)

        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)

# same concept as above deleting the product
@router.delete("/items/{product_id}", status_code=status.HTTP_200_OK)
def delete_cart_item(product_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return cart_service.remove_from_cart(
            db=db,
            user_id=current_user.id,
            product_id=product_id
        )

    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))