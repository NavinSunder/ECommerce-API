from datetime import datetime, timezone
from sqlalchemy.orm import Session
from models.refresh_token import RefreshToken

def create_refresh_token_record(db: Session, refresh_id: str, user_id: int, expires_at: datetime) -> RefreshToken:
    token_record = RefreshToken(refresh_id = refresh_id, user_id = user_id, expires_at = expires_at, revoked = False)

    db.add(token_record)
    db.commit()
    db.refresh(token_record)

    return token_record

# this functions marks that the refresh token is expired and this cant be used anymore
def revoke_refresh_token(db: Session, token_record: RefreshToken) -> None:
    token_record.revoked = True
    db.commit()

# this is to enable rotating token -> user logout -> revoke the access token
def get_refresh_token_by_id(db: Session, refresh_id: str) -> RefreshToken | None:
    return(db.query(RefreshToken).filter(RefreshToken.refresh_id == refresh_id).first())

# to revoke the refresh token on logout
def revoke_refresh_token(db: Session, token_record: RefreshToken) -> None:
    token_record.revoked = True
    db.commit()

