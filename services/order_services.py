import decimal as Decimal
from sqlalchemy.orm import Session
from repositories import cart_repository, order_repositories, product_repository

# to validate cart items and calculate total amount
def validate_cart_items_and_calculate_total(db: Session, cart):
    total_amount = Decimal("0.00")
    order_items = []

    if not cart.items:
        raise ValueError("cart is empty")

    for item in cart.items:
        product = product_repository.get_product_by_id(db, item.product_id)
        if not product:
            raise ValueError(f"product with id {item.product_id} does not exist.")
        if item.quantity > product.quantity:
            raise ValueError(f"insufficient stock for product {product.name}")
        
        subtotal = product.price * item.quantity
        total_amount += subtotal

        order_items.append({
            "product_id": product.id,
            "product_name": product.name,
            "quantity": item.quantity,
            "unit_price": Decimal(product.price)
        })

        return total_amount, order_items

# check out function 
def create_order_from_cart(db: Session, user_id: int):
    try:
        # to get the user's cart
        cart = cart_repository.get_cart_by_user_id(db, user_id)
        if not cart:
            raise ValueError("cart not found for the user.")

        # to validate cart items and calculate total amount
        total_amount, order_items = validate_cart_items_and_calculate_total(db, cart)

        # to create the order
        new_order = order_repositories.create_order(db, user_id, total_amount)

        # to update the inventory and create order items
        for item in order_items:
            product = product_repository.get_product_by_id(db, item["product_id"])
            product.quantity -= item["quantity"]
            db.commit()

            order_repositories.create_order_item(
                db,
                order_id=new_order.id,
                product_id=item["product_id"],
                product_name=item["product_name"],
                quantity=item["quantity"],
                unit_price=item["unit_price"]
            )

        # to clear the cart after order creation
        for cart_item in cart.items:
            db.delete(cart_item)

        # commit the final changes to the database
        db.commit()
        db.refresh(new_order)

        return new_order

    except Exception:
        db.rollback()
        raise

def get_user_orders(db: Session, user_id: int):
    return order_repositories.get_orders_by_user_id(db=db,user_id=user_id)

# to get a specific order by id for a user
def get_user_order_by_id(db: Session, user_id: int, order_id: int):
    order =  order_repositories.get_order_by_id(db=db, user_id=user_id, order_id=order_id)

    if not order:
        return ValueError(f"order with id {order_id} not found for the user.")

    return order

