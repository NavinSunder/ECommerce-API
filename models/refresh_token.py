from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String
from database import Base

class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(Integer, primary_key=True, index=True)
    refresh_id = Column(String(50), unique=True, nullable=False, index=True)    # unique identifier for refresh token
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True) # cascade: automatically deletes the child table when referenced row is deleted from the parent table
    expires_at = Column(DateTime(timezone=True), nullable=False)
    revoked = Column(Boolean, default=False, nullable=False)    # tracks if the refresh token has been invalidated