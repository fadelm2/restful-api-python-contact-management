import math
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.config.database import get_db
import app.model.contact_dto as contact_dto
import app.usecase.contact_usecase as contact_usecase
from app.delivery.middleware import get_current_auth, require_admin_role
from app.model.user_dto import Auth
from app.model.dto import WebResponse, PageMetadata

router = APIRouter(prefix="/api/contacts", tags=["Contacts"])

@router.post("", response_model=WebResponse[contact_dto.ContactResponse])
def create(
    req: contact_dto.CreateContactRequest,
    auth: Auth = Depends(get_current_auth),
    db: Session = Depends(get_db)
):
    res = contact_usecase.create_contact(db, req, auth.id)
    return WebResponse(data=res)

@router.put("/{contactId}", response_model=WebResponse[contact_dto.ContactResponse])
def update(
    contactId: str,
    req: contact_dto.UpdateContactRequest,
    auth: Auth = Depends(get_current_auth),
    db: Session = Depends(get_db)
):
    res = contact_usecase.update_contact(db, contactId, req, auth.id)
    return WebResponse(data=res)

@router.get("/{contactId}", response_model=WebResponse[contact_dto.ContactResponse])
def get(
    contactId: str,
    auth: Auth = Depends(get_current_auth),
    db: Session = Depends(get_db)
):
    res = contact_usecase.get_contact_by_id(db, contactId, auth.id)
    return WebResponse(data=res)

@router.delete("/{contactId}", response_model=WebResponse[bool])
def delete(
    contactId: str,
    auth: Auth = Depends(get_current_auth),
    db: Session = Depends(get_db)
):
    res = contact_usecase.delete_contact(db, contactId, auth.id)
    return WebResponse(data=res)

@router.get("", response_model=WebResponse[List[contact_dto.ContactResponse]])
def list_contacts(
    name: Optional[str] = Query("", max_length=100),
    email: Optional[str] = Query("", max_length=200),
    phone: Optional[str] = Query("", max_length=20),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    auth: Auth = Depends(get_current_auth),
    db: Session = Depends(get_db)
):
    req = contact_dto.SearchContactRequest(
        name=name,
        email=email,
        phone=phone,
        page=page,
        size=size
    )
    
    contacts, total = contact_usecase.search_contacts(db, auth.id, req)
    
    total_page = int(math.ceil(total / size)) if size > 0 else 0
    paging = PageMetadata(
        page=page,
        size=size,
        total_item=total,
        total_page=total_page
    )
    
    return WebResponse(data=contacts, paging=paging)
