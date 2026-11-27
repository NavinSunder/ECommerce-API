from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from schemas.users import userCreate, userResponse, userLogin, TokenResponse, RefreshTokenRequest
from services.user_service import register_user, login_user
from core.security import create_access_token, create_refresh_token, decode_refresh_token
from core.dependencies import get_current_user, get_current_admin # admin based authorization
from models.users import User
from repositories.user_repository import get_user_by_id
from datetime import datetime, timezone
from repositories.refresh_token_repository import create_refresh_token_record, get_refresh_token_by_id, revoke_refresh_token



# tag: Creates a group of related endpoints
router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=userResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: userCreate, db: Session = Depends(get_db)):
    try:
        return register_user(db, user_data)

    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error

    # to handle duplicates email inserted by a concurrent request
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="email is already registered") from error


@router.post("/login/", response_model=TokenResponse)
def login(login_data: userLogin, db: Session = Depends(get_db)):
    try:
        user = login_user(db, login_data)
        access_token = create_access_token(data={"sub": str(user.id)})
        refresh_token = create_refresh_token(data={"sub": str(user.id)})

        # decode the refresh token to get its claims
        refresh_payload = decode_refresh_token(refresh_token)

        expires_at = datetime.fromtimestamp(refresh_payload["exp"], tz = timezone.utc)

        create_refresh_token_record(db = db, refresh_id = refresh_payload["refresh_id"], user_id = user.id, expires_at = expires_at)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }

    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid email/password") from error

# making use of postgresDB instead of just relying on JWT
@router.post("/refresh/", response_model=TokenResponse)
def refresh_access_token(token_data: RefreshTokenRequest, db: Session = Depends(get_db)):
    try:
        payload = decode_refresh_token(token_data.refresh_token)
        user_id = payload.get("sub")
        refresh_id = payload.get("refresh_id")

        if (
            not isinstance(user_id, str)
            or not user_id.isdecimal()
            or not isinstance(refresh_id, str)
        ):
            raise ValueError("Invalid token claims")

        token_record = get_refresh_token_by_id(db, refresh_id)

        if token_record is None or token_record.revoked:
            raise ValueError("Refresh token is revoked or not found")

        if token_record.user_id != int(user_id):
            raise ValueError("Refresh token user mismatch")

        now = datetime.now(timezone.utc)
        expires_at = token_record.expires_at

        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        if expires_at <= now:
            raise ValueError("Refresh token has expired")

        revoke_refresh_token(db, token_record)

        new_access_token = create_access_token(data={"sub": user_id})

        new_refresh_token = create_refresh_token(data={"sub": user_id})

        new_payload = decode_refresh_token(new_refresh_token)
        new_expires_at = datetime.fromtimestamp(new_payload["exp"],tz=timezone.utc)

        create_refresh_token_record(
            db=db,
            refresh_id=new_payload["refresh_id"],
            user_id=int(user_id),
            expires_at=new_expires_at,
        )

        return {
            "access_token": new_access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer",
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid, expired, or revoked refresh token",
        ) from error

@router.get("/me/", response_model=userResponse)
# fastapi to run the authentication dependency first before running the endpoint
def get_my_profile(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("/admin-check/")
def admin_check(current_admin: User = Depends(get_current_admin)):
    return {
        "message": "admin access granted",
        "admin_id": current_admin.id,
        "name": current_admin.name
    }
    
@router .post("/logout/")
def logout(token_data: RefreshTokenRequest, db: Session = Depends(get_db)):
    try: 
        payload = decode_refresh_token(token_data.refresh_token)
        refresh_id = payload.get("refresh_id")

        if not isinstance(refresh_id, str):
            raise ValueError("Invalid refresh id")

        token_record = get_refresh_token_by_id(db, refresh_id)

        if token_record is None or token_record.revoked:
            raise ValueError("Refresh token not found or already revoked")

        revoke_refresh_token(db, token_record)

        return {"message": "successfully logged out"}

    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid or revoked refresh token") from error
        



