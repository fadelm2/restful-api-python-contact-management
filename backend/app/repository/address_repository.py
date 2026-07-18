from sqlalchemy.orm import Session
from typing import Optional, List
from app.entity.models import Address
from app.repository.base_repository import BaseRepository

class AddressRepository(BaseRepository[Address]):
    def __init__(self):
        super().__init__(Address)

    def find_by_id_and_contact_id(self, db: Session, address_id: str, contact_id: str) -> Optional[Address]:
        return db.query(Address).filter(Address.id == address_id, Address.contact_id == contact_id).first()

    def find_all_by_contact_id(self, db: Session, contact_id: str) -> List[Address]:
        return db.query(Address).filter(Address.contact_id == contact_id).all()
