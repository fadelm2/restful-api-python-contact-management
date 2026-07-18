from sqlalchemy.orm import Session
from typing import Generic, TypeVar, Optional, Any

T = TypeVar('T')

class BaseRepository(Generic[T]):
    def __init__(self, model_class: T):
        self.model_class = model_class

    def create(self, db: Session, entity: T) -> T:
        db.add(entity)
        # Transactions are committed in usecase layer to match Go transactional rollback,
        # but we flush here to get generated attributes.
        db.flush()
        return entity

    def update(self, db: Session, entity: T) -> T:
        db.flush()
        return entity

    def delete(self, db: Session, entity: T) -> None:
        db.delete(entity)
        db.flush()

    def count_by_id(self, db: Session, id_val: Any) -> int:
        return db.query(self.model_class).filter(self.model_class.id == id_val).count()

    def find_by_id(self, db: Session, id_val: Any) -> Optional[T]:
        return db.query(self.model_class).filter(self.model_class.id == id_val).first()
