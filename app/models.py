from pydantic import BaseModel, Field
from typing import Optional

class OrgCreate(BaseModel):
    organization_name: str = Field(..., min_length=2)
    email: str
    password: str

class OrgGet(BaseModel):
    organization_name: str

class OrgUpdate(BaseModel):
    current_name: str
    new_name: Optional[str]
    email: Optional[str]
    password: Optional[str]

class AdminLogin(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
