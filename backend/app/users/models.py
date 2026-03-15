from pydantic import BaseModel, EmailStr, Field
from typing import Optional

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: str = "public"  # admin, operator, analyst, public

class UserOut(BaseModel):
    id: str = Field(alias="_id")
    email: EmailStr
    role: str

    class Config:
        populate_by_name = True

class UserLogin(BaseModel):
    email: EmailStr
    password: str