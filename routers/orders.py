from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from core.dependencies import get_current_user
from services import order_services
from schemas.orders import OrderResponse

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.post("/checkout", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def checkout(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return order_services.create_order_from_cart(db=db,user_id=current_user.id)

    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(error))

@router.get("/",response_model=list[OrderResponse],status_code=status.HTTP_200_OK)
def get_orders(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    return order_services.get_user_orders(db=db, user_id=current_user.id)

@router.get("/{order_id}",response_model=OrderResponse,status_code=status.HTTP_200_OK)
def get_order(order_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return order_services.get_user_order_by_id(db=db,order_id=order_id,user_id=current_user.id)

    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=str(error))

