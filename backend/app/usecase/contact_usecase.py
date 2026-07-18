import time
import uuid
from typing import List, Tuple, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.entity.models import Contact
from app.model.contact_dto import CreateContactRequest, UpdateContactRequest, SearchContactRequest, ContactResponse
from app.repository.contact_repository import ContactRepository
from app.gateway.messaging.contact_producer import ContactProducer

contact_repo = ContactRepository()
contact_producer = ContactProducer()

def create_contact(db: Session, req: CreateContactRequest, user_id: str) -> ContactResponse:
    now_milli = int(time.time() * 1000)
    contact_id = str(uuid.uuid4())
    
    new_contact = Contact(
        id=contact_id,
        first_name=req.first_name,
        last_name=req.last_name,
        email=str(req.email) if req.email else None,
        phone=req.phone,
        user_id=user_id,
        created_at=now_milli,
        updated_at=now_milli
    )
    
    contact_repo.create(db, new_contact)
    db.commit()
    
    # Publish event
    event_data = {
        "id": new_contact.id,
        "first_name": new_contact.first_name,
        "last_name": new_contact.last_name or "",
        "email": new_contact.email or "",
        "phone": new_contact.phone or "",
        "user_id": new_contact.user_id,
        "created_at": new_contact.created_at,
        "updated_at": new_contact.updated_at
    }
    contact_producer.send_contact_event(new_contact.id, "CREATE", event_data)
    
    return ContactResponse.from_orm(new_contact)

def update_contact(db: Session, contact_id: str, req: UpdateContactRequest, user_id: str) -> ContactResponse:
    contact = contact_repo.find_by_id_and_user_id(db, contact_id, user_id)
    if not contact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contact not found"
        )
        
    contact.first_name = req.first_name
    contact.last_name = req.last_name
    contact.email = str(req.email) if req.email else None
    contact.phone = req.phone
    contact.updated_at = int(time.time() * 1000)
    
    contact_repo.update(db, contact)
    db.commit()
    
    # Publish event
    event_data = {
        "id": contact.id,
        "first_name": contact.first_name,
        "last_name": contact.last_name or "",
        "email": contact.email or "",
        "phone": contact.phone or "",
        "user_id": contact.user_id,
        "created_at": contact.created_at,
        "updated_at": contact.updated_at
    }
    contact_producer.send_contact_event(contact.id, "UPDATE", event_data)
    
    return ContactResponse.from_orm(contact)

def get_contact_by_id(db: Session, contact_id: str, user_id: str) -> ContactResponse:
    contact = contact_repo.find_by_id_and_user_id(db, contact_id, user_id)
    if not contact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contact not found"
        )
    return ContactResponse.from_orm(contact)

def delete_contact(db: Session, contact_id: str, user_id: str) -> bool:
    contact = contact_repo.find_by_id_and_user_id(db, contact_id, user_id)
    if not contact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contact not found"
        )
    
    contact_repo.delete(db, contact)
    db.commit()
    
    # Publish delete event
    event_data = {
        "id": contact_id,
        "user_id": user_id
    }
    contact_producer.send_contact_event(contact_id, "DELETE", event_data)
    return True

def search_contacts(db: Session, user_id: str, req: SearchContactRequest) -> Tuple[List[ContactResponse], int]:
    contacts, total = contact_repo.search_contacts(db, user_id, req)
    responses = [ContactResponse.from_orm(c) for c in contacts]
    return responses, total
