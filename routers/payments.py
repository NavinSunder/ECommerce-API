from fastapi import APIRouter, Depends, HTTPException, status, Request, Header
from sqlalchemy.orm import Session
import stripe

from database import get_db
from core.dependencies import get_current_user
from services import payment_services
from integrations import stripe_client

router = APIRouter(prefix="/payments", tags=["Payments"])

@router.post("/checkout/{order_id}",status_code=status.HTTP_200_OK)
def create_payment(order_id: int,db: Session = Depends(get_db),current_user = Depends(get_current_user)):
    try:
        return payment_services.create_payment_session(db=db,order_id=order_id,user_id=current_user.id)

    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(error))

@router.post("/webhook")
async def stripe_webhook(request: Request,stripe_signature: str = Header(None)):
    payload = await request.body()

    try:
        event = stripe_client.construct_webhook_event(payload=payload,signature=stripe_signature)

    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Invalid payload")

    except stripe.SignatureVerificationError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Invalid Stripe signature")

    return {"message": "Webhook received"}

@router.post("/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db), stripe_signature: str = Header(None)):
    payload = await request.body()

    try:
        event = stripe_client.construct_webhook_event(payload=payload,signature=stripe_signature)

    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Invalid payload")

    except stripe.SignatureVerificationError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Invalid Stripe signature")

    # Handle successful checkout
    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        if session.payment_status == "paid":
            order_id = session.metadata.order_id
            try:
                payment_services.handle_successful_payment(db=db,order_id=int(order_id))

            except ValueError as error:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(error))

    return {"message": "webhook processed successfully"}