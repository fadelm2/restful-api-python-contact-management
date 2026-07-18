import time
import uuid
from typing import List
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.entity.models import Address
from app.model.address_dto import CreateAddressRequest, UpdateAddressRequest, AddressResponse
from app.repository.address_repository import AddressRepository
from app.repository.contact_repository import ContactRepository
from app.gateway.messaging.address_producer import AddressProducer

address_repo = AddressRepository()
contact_repo = ContactRepository()
address_producer = AddressProducer()

def verify_contact_owner(db: Session, contact_id: str, user_id: str):
    contact = contact_repo.find_by_id_and_user_id(db, contact_id, user_id)
    if not contact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contact not found"
        )
    return contact

def create_address(db: Session, contact_id: str, req: CreateAddressRequest, user_id: str) -> AddressResponse:
    verify_contact_owner(db, contact_id, user_id)
    
    now_milli = int(time.time() * 1000)
    address_id = str(uuid.uuid4())
    
    new_address = Address(
        id=address_id,
        contact_id=contact_id,
        street=req.street,
        city=req.city,
        province=req.province,
        postal_code=req.postal_code,
        country=req.country,
        created_at=now_milli,
        updated_at=now_milli
    )
    
    address_repo.create(db, new_address)
    db.commit()
    
    # Publish event
    event_data = {
        "id": new_address.id,
        "contact_id": new_address.contact_id,
        "street": new_address.street or "",
        "city": new_address.city or "",
        "province": new_address.province or "",
        "postal_code": new_address.postal_code or "",
        "country": new_address.country or "",
        "created_at": new_address.created_at,
        "updated_at": new_address.updated_at
    }
    address_producer.send_address_event(new_address.id, "CREATE", event_data)
    
    return AddressResponse.from_orm(new_address)

def update_address(db: Session, contact_id: str, address_id: str, req: UpdateAddressRequest, user_id: str) -> AddressResponse:
    verify_contact_owner(db, contact_id, user_id)
    
    address = address_repo.find_by_id_and_contact_id(db, address_id, contact_id)
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found"
        )
        
    address.street = req.street
    address.city = req.city
    address.province = req.province
    address.postal_code = req.postal_code
    address.country = req.country
    address.updated_at = int(time.time() * 1000)
    
    address_repo.update(db, address)
    db.commit()
    
    # Publish event
    event_data = {
        "id": address.id,
        "contact_id": address.contact_id,
        "street": address.street or "",
        "city": address.city or "",
        "province": address.province or "",
        "postal_code": address.postal_code or "",
        "country": address.country or "",
        "created_at": address.created_at,
        "updated_at": address.updated_at
    }
    address_producer.send_address_event(address.id, "UPDATE", event_data)
    
    return AddressResponse.from_orm(address)

def get_address_by_id(db: Session, contact_id: str, address_id: str, user_id: str) -> AddressResponse:
    verify_contact_owner(db, contact_id, user_id)
    
    address = address_repo.find_by_id_and_contact_id(db, address_id, contact_id)
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found"
        )
    return AddressResponse.from_orm(address)

def delete_address(db: Session, contact_id: str, address_id: str, user_id: str) -> bool:
    verify_contact_owner(db, contact_id, user_id)
    
    address = address_repo.find_by_id_and_contact_id(db, address_id, contact_id)
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found"
        )
        
    address_repo.delete(db, address)
    db.commit()
    
    # Publish event
    event_data = {
        "id": address_id,
        "contact_id": contact_id
    }
    address_producer.send_address_event(address_id, "DELETE", event_data)
    return True

def list_addresses(db: Session, contact_id: str, user_id: str) -> List[AddressResponse]:
    verify_contact_owner(db, contact_id, user_id)
    
    addresses = address_repo.find_all_by_contact_id(db, contact_id)
    return [AddressResponse.from_orm(a) for a in addresses]
