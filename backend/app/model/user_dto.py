from pydantic import BaseModel, Field, EmailStr, model_validator
from typing import Optional

class Auth(BaseModel):
    id: str
    role_id: str

class RegisterUserRequest(BaseModel):
    id: Optional[str] = Field(None, max_length=100)
    password: str = Field(..., max_length=100)
    name: Optional[str] = Field(None, max_length=100)
    email: Optional[str] = Field(None, max_length=200)
    company_name: Optional[str] = Field(None, max_length=100)
    region_id: Optional[str] = Field(None, max_length=50)

    @model_validator(mode='before')
    @classmethod
    def populate_missing_fields(cls, data):
        if isinstance(data, dict):
            # If id is missing but username is provided (e.g. React frontend)
            if not data.get('id'):
                data['id'] = data.get('username')
            # If name is missing but username/id is provided
            if not data.get('name'):
                data['name'] = data.get('username') or data.get('id')
        return data

class LoginUserRequest(BaseModel):
    id: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

class UpdateUserRequest(BaseModel):
    password: Optional[str] = Field(None, max_length=100)
    name: Optional[str] = Field(None, alias="username", max_length=100)
    email: Optional[EmailStr] = None
    company_name: Optional[str] = Field(None, max_length=250)
    region_id: Optional[str] = Field(None, max_length=50)

    class Config:
        populate_by_name = True

class UserResponse(BaseModel):
    id: str
    username: str
    role_id: int
    company_name: str
    email: str
    token: Optional[str] = None
    region_id: Optional[str] = None
    created_at: int
    updated_at: int

    class Config:
        from_attributes = True
        populate_by_name = True
