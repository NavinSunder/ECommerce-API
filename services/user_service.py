from sqlalchemy.orm import Session
from repositories.user_repository import get_user_by_email, create_user
from core.security import hash_password, verify_password
from schemas.users import userCreate, userLogin

def register_user(db: Session, user_data: userCreate):
    existing_user = get_user_by_email(db, user_data.email)

    if existing_user:
        raise ValueError("email is already registered")

    hashed_password = hash_password(user_data.password)

    new_user = create_user(
        db = db,
        name = user_data.name,
        email = str(user_data.email),
        password_hash = hashed_password
    )

    return new_user


def login_user(db: Session, login_data: userLogin):
    email = str(login_data.email).strip()

    user = get_user_by_email(db, email)

    if not user:
        raise ValueError("invalid email/password")

    if not verify_password(login_data.password, user.password_hash):
        raise ValueError("invalid email/password")

    return user