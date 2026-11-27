from sqlalchemy.orm import Session
from models.orders import Order, OrderItem


def create_order(db:Session, user_id:int, total_amount):
    new_order = Order(
        user_id=user_id,
        total_amount=total_amount,
        status="pending",
        payment_status="pending"
    )

    db.add(new_order)
    # db.commit()
    # since one bucket is used for oen user to maintain the order and order items, flush is used to get the order id bofore committing the changes to the database.
    # this also ensures that the if the serivce is down, the order is not created and the order items are not created as well.
    db.flush()
    db.refresh(new_order)

    return new_order

def create_order_item(db:Session, order_id:int, product_id:int, product_name:str, quantity:int, unit_price):
    new_order_item = OrderItem(
        order_id=order_id,
        product_id=product_id,
        product_name=product_name,
        quantity=quantity,
        unit_price=unit_price
    )

    db.add(new_order_item)
    #db.commit()
    db.flush()
    db.refresh(new_order_item)

    return new_order_item

def get_order_by_user_id(db:Session, user_id:int) -> list[Order]:
    return db.query(Order).filter(Order.user_id == user_id).order_by(Order.created_at.desc()).all()

def get_order_by_id(db:Session, order_id:int, user_id:int) -> Order | None:
    return db.query(Order).filter(Order.id == order_id, Order.user_id == user_id).first()

def update_order_status(db:Session, order:Order, status:str, payment_status:str) -> Order:
    order.status = status
    order.payment_status = payment_status

    db.flush() # to send changes to the database without committing, so that the changes can be rolled back if needed

    return order

def get_order_by_id_for_update(db: Session,order_id: int) -> Order | None:
    return db.query(Order).filter(Order.id == order_id).with_for_update().first()

