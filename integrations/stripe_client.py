import stripe
from core.config import config

stripe.api_key = config.STRIPE_SECRET_KEY


def create_checkout_session(order_id: int,total_amount,product_name: str):
    session = stripe.checkout.Session.create(mode="payment",
        line_items=[
            {
                "price_data": {
                    "currency": "inr",
                    "product_data": {
                        "name": product_name
                    },
                    "unit_amount": int(total_amount * 100)
                },
                "quantity": 1
            }
        ],
        success_url="http://localhost:8000/payments/success",
        cancel_url="http://localhost:8000/payments/cancel",
        metadata={"order_id": str(order_id)}
    )

    return session

# this is for webhook
# webhook: an automated HTTP callback that sends real-time event data from one application to another when a specific event happens
def construct_webhook_event(payload: bytes, signature: str):
    return stripe.Webhook.construct_event(payload=payload,sig_header=signature,secret=config.STRIPE_WEBHOOK_SECRET)

