from sqlalchemy.orm import Session
from models.shopping_cart import Cart, CartItem

def get_cart_by_user(db: Session, user_id: int) -> Cart | None:
    return db.query(Cart).filter(Cart.user_id == user_id).first()

def create_cart(db: Session, user_id: int) -> Cart:
    new_cart = Cart(
        user_id = user_id
    )

    db.add(new_cart)
    db.commit()
    db.refresh(new_cart)

    return new_cart

def add_cart_item(db: Session, cart_id: int, product_id: int, quantity: int) -> CartItem:
    new_cart_item = CartItem(
        cart_id = cart_id,
        product_id = product_id,
        quantity = quantity
    )

    db.add(new_cart_item)
    db.commit()
    db.refresh(new_cart_item)

def get_cart_item(db:Session, cart_id: int, product_id: int) -> CartItem | None:
    return db.query(CartItem).filter(CartItem.cart_id == cart_id, CartItem.product_id == product_id).first()

def get_all_cart_items(db: Session, cart_id: int) ->list[CartItem]:
    return db.query(CartItem).filter(CartItem.cart_id == cart_id).all()

def update_cart_item_quantity(db: Session, cart_item: CartItem, quantity: int) -> CartItem:
    cart_item.quantity = quantity

    db.commit()
    db.refresh(cart_item)

    return cart_item

def cart_item(db:Session, cart_item: CartItem) -> None:
    db.delete(cart_item)
    db.commit()

    

