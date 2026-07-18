from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.config.database import get_db
import app.model.user_dto as user_dto
import app.usecase.auth_usecase as auth_usecase

router = APIRouter(tags=["Auth"])

@router.post("/register", response_model=user_dto.UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: user_dto.UserCreate, db: Session = Depends(get_db)):
    return auth_usecase.register_user(db, user_data)

@router.post("/login", response_model=user_dto.Token)
def login(user_data: user_dto.UserCreate, db: Session = Depends(get_db)):
    return auth_usecase.authenticate_user(db, user_data)
