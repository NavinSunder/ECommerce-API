from sqlalchemy.orm import Session
from repositories import order_repositories
from integrations import stripe_client
from repositories import product_repository, cart_repository

def create_payment_session(db: Session,order_id: int,user_id: int):
    # retrieve the order
    order = order_repositories.get_order_by_id(db=db, order_id=order_id, user_id=user_id)

    if not order:
        raise ValueError("order not found")

    # check payment status
    if order.payment_status != "pending":
        raise ValueError("Order is not eligible for payment")

    # create Stripe Checkout Session
    session = stripe_client.create_checkout_session(
        order_id=order.id,
        total_amount=order.total_amount,
        product_name=f"Order #{order.id}"
    )

    # save the stripe session ID to the order
    order.stripe_session_id = session.id

    db.commit()
    db.refresh(order)
    

    return {
        "checkout_url": session.url,
        "session_id": session.id
    }

def handle_successful_payment(db: Session,order_id: int):
    try:
        # Retrieve and lock the order
        order = order_repositories.get_order_by_id_for_update(db, order_id)

        if not order:
            raise ValueError("Order not found")

        # prevent duplicate processing
        if order.payment_status == "paid":
            return order

        # retrieve the order's user cart
        cart = cart_repository.get_cart_by_user_id(db, order.user_id)

        # deduct inventory for each order item
        for item in order.items:
            product = product_repository.get_product_by_id(db, item.product_id)

            if not product or product.quantity < item.quantity:
                raise ValueError(f"insufficient stock for product {item.product_name}")

            product.quantity -= item.quantity

        # clear the cart
        if cart:
            for cart_item in cart.items:
                db.delete(cart_item)

        # update order status
        order_repositories.update_order_status(
            db=db,
            order=order,
            status="confirmed",
            payment_status="paid"
        )

        db.commit()
        db.refresh(order)

        return order

    except Exception:
        db.rollback()
        raise