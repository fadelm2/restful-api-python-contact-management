from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from app.model.address_dto import AddressResponse

class CreateContactRequest(BaseModel):
    first_name: str = Field(..., max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)

class UpdateContactRequest(BaseModel):
    first_name: str = Field(..., max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)

class SearchContactRequest(BaseModel):
    name: Optional[str] = Field("", max_length=100)
    email: Optional[str] = Field("", max_length=200)
    phone: Optional[str] = Field("", max_length=20)
    page: int = Field(1, ge=1)
    size: int = Field(10, ge=1, le=100)

class ContactResponse(BaseModel):
    id: str
    first_name: str
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    created_at: int
    updated_at: int
    addresses: Optional[List[AddressResponse]] = None

    class Config:
        from_attributes = True
