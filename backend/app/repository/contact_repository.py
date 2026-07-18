from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional, List, Tuple
from app.entity.models import Contact
from app.model.contact_dto import SearchContactRequest
from app.repository.base_repository import BaseRepository

class ContactRepository(BaseRepository[Contact]):
    def __init__(self):
        super().__init__(Contact)

    def find_by_id_and_user_id(self, db: Session, contact_id: str, user_id: str) -> Optional[Contact]:
        return db.query(Contact).filter(Contact.id == contact_id, Contact.user_id == user_id).first()

    def search_contacts(self, db: Session, user_id: str, req: SearchContactRequest) -> Tuple[List[Contact], int]:
        query = db.query(Contact).filter(Contact.user_id == user_id)

        if req.name:
            name_pattern = f"%{req.name}%"
            query = query.filter(
                or_(
                    Contact.first_name.like(name_pattern),
                    Contact.last_name.like(name_pattern)
                )
            )

        if req.phone:
            query = query.filter(Contact.phone.like(f"%{req.phone}%"))

        if req.email:
            query = query.filter(Contact.email.like(f"%{req.email}%"))

        # Count total
        total = query.count()

        # Paginate
        offset = (req.page - 1) * req.size
        contacts = query.offset(offset).limit(req.size).all()

        return contacts, total
