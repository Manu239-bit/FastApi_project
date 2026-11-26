from pydantic import BaseModel, EmailStr


#Schemas for create new user
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: str

#Schema for user login
class UserLogin(BaseModel):
    username: str
    password: str

