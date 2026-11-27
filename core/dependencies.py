from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from database import get_db
from core.security import decode_access_key
from repositories.user_repository import get_user_by_id
from models.users import User

# ensures that the fastapi doesnt raise an authentication error when the bearer is broken/missing
bearer_scheme = HTTPBearer(auto_error=False)

def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme), db: Session = Depends(get_db)) -> User:
    # rejects the request without a bearer token
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="not authenticated", headers={"WWW-Authenticate": "Bearer"})

    try:
        payload = decode_access_key(credentials.credentials)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="couldn't validate creds", headers={"WWW-Authenticate": "Bearer"}) from error

    # to extract the user id from the token
    subject = payload.get("sub")

    if not isinstance(subject, str) or not subject.isdecimal():
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="couldn't validate creds", headers={"WWW-Authenticate": "Bearer"})

    # fetch user from the database
    user = get_user_by_id(db, int(subject))

    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="couldn't validate creds", headers={"WWW-Authenticate": "Bearer"})

    return user

# to provide admin based dependencies to the user
def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="admin access required")

    return current_user