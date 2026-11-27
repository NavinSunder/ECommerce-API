from sqlalchemy.orm import Session
from models.users import User

def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email).first()

# to create a reusable dependency that check JWT and identifies the user based on the request made
def get_user_by_id(db: Session, user_id:int) -> User | None:
    return db.query(User).filter(User.id == user_id).first()

def create_user(db: Session, name: str, email: str, password_hash: str) -> User:
    db_user = User(
        name = name,
        email = email,
        password_hash = password_hash
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user