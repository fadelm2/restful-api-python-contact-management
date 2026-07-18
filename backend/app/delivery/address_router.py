from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
import app.model.address_dto as address_dto
import app.usecase.address_usecase as address_usecase
from app.delivery.middleware import get_current_auth
from app.model.user_dto import Auth
from app.model.dto import WebResponse

router = APIRouter(prefix="/api/contacts/{contactId}/addresses", tags=["Addresses"])

@router.post("", response_model=WebResponse[address_dto.AddressResponse])
def create(
    contactId: str,
    req: address_dto.CreateAddressRequest,
    auth: Auth = Depends(get_current_auth),
    db: Session = Depends(get_db)
):
    res = address_usecase.create_address(db, contactId, req, auth.id)
    return WebResponse(data=res)

@router.put("/{addressId}", response_model=WebResponse[address_dto.AddressResponse])
def update(
    contactId: str,
    addressId: str,
    req: address_dto.UpdateAddressRequest,
    auth: Auth = Depends(get_current_auth),
    db: Session = Depends(get_db)
):
    res = address_usecase.update_address(db, contactId, addressId, req, auth.id)
    return WebResponse(data=res)

@router.get("/{addressId}", response_model=WebResponse[address_dto.AddressResponse])
def get(
    contactId: str,
    addressId: str,
    auth: Auth = Depends(get_current_auth),
    db: Session = Depends(get_db)
):
    res = address_usecase.get_address_by_id(db, contactId, addressId, auth.id)
    return WebResponse(data=res)

@router.delete("/{addressId}", response_model=WebResponse[bool])
def delete(
    contactId: str,
    addressId: str,
    auth: Auth = Depends(get_current_auth),
    db: Session = Depends(get_db)
):
    res = address_usecase.delete_address(db, contactId, addressId, auth.id)
    return WebResponse(data=res)

@router.get("", response_model=WebResponse[List[address_dto.AddressResponse]])
def list_addresses(
    contactId: str,
    auth: Auth = Depends(get_current_auth),
    db: Session = Depends(get_db)
):
    res = address_usecase.list_addresses(db, contactId, auth.id)
    return WebResponse(data=res)
