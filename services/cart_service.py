from sqlalchemy.orm import Session
from repositories import cart_repository, product_repository
from models.shopping_cart import CartItem, Cart

# if cart not found, create a new cart for the given user id
def get_or_create_cart(db: Session, user_id: int) -> Cart:
    cart = cart_repository.get_cart_by_user(db, user_id)

    if cart:
        return cart

    return cart_repository.create_cart(db, user_id)

def add_to_cart(db: Session, user_id: int, product_id: int, quantity: int):
    product = product_repository.get_product_by_id(db, product_id)

    if not product:
        raise ValueError("Product not found")
    # if product isnt available
    if not product.is_available:
        raise ValueError("Product is currently unavailable")

    # check for user cart, if not present create one
    cart = get_or_create_cart(db, user_id)

    # check if product already in the cart
    existing_item = cart_repository.get_cart_item(db, cart.id, product_id)

    # calculate final quantity
    if existing_item:
        new_quantity = existing_item.quantity + quantity
    else:
        new_quantity = quantity

    # check available stock
    if new_quantity > product.quantity:
        raise ValueError("Requested quantity exceeds available stock")

    # update existing item if not found add a new one
    if existing_item:
        return cart_repository.update_cart_item_quantity(db, existing_item, new_quantity)

    return cart_repository.add_cart_item(db, cart.id, product_id, quantity)

def get_user_cart(db: Session, user_id: int) -> Cart:
    cart = cart_repository.get_cart_by_user_id(db, user_id)

    if not cart:
        raise ValueError("Cart not found")

    return cart

def update_cart_quantity(db: Session, user_id: int, product_id: int, quantity: int):
    cart = get_user_cart(db, user_id)

    product = product_repository.get_product_by_id(db, product_id)

    if not product:
        raise ValueError("Product not found")

    if not product.is_available:
        raise ValueError("Product is currently unavailable")

    cart_item = cart_repository.get_cart_item(db, cart.id, product_id)

    if not cart_item:
        raise ValueError("Product not found in cart")

    if quantity > product.quantity:
        raise ValueError("Requested quantity exceeds available stock")

    return cart_repository.update_cart_item_quantity(db, cart_item, quantity)

def remove_from_cart(db: Session, user_id: int, product_id: int):
    cart = get_user_cart(db, user_id)
    cart_item = cart_repository.get_cart_item(db, cart.id, product_id)

    if not cart_item:
        raise ValueError("Product not found in cart")
    cart_repository.delete_cart_item(db, cart_item)
    
    return {"message": "Product removed from cart"}

