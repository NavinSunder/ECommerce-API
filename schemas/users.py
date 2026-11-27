from pydantic import BaseModel, ConfigDict, EmailStr, Field

class userCreate(BaseModel):
    name: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class userResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    is_admin: bool

    model_config = ConfigDict(from_attributes=True)

class userLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

# this is token response based on the token which gets genereated
class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str

class RefreshTokenRequest(BaseModel):
    refresh_token: str