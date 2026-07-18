import time
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.orm import Session
import jwt
from fastapi import HTTPException, status

from app.config import settings
from app.entity.models import User
from app.model.user_dto import RegisterUserRequest, LoginUserRequest, UpdateUserRequest, UserResponse
from app.repository.user_repository import UserRepository
from app.gateway.messaging.user_producer import UserProducer

import bcrypt

pwd_context = None # Deprecated passlib
user_repo = UserRepository()
user_producer = UserProducer()

ALGORITHM = "HS256"

def get_password_hash(password: str) -> str:
    password_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        plain_bytes = plain_password.encode('utf-8')
        hashed_bytes = hashed_password.encode('utf-8')
        # GORM hashes starting with $2a$ are fully supported by python bcrypt
        return bcrypt.checkpw(plain_bytes, hashed_bytes)
    except Exception as e:
        print(f"Bcrypt verification error: {e}")
        return False

def generate_jwt(user: User) -> str:
    now = int(time.time())
    payload = {
        "id": user.id,
        "role": str(user.role_id),
        "name": user.username,
        "region_id": user.region_id or "",
        "iat": now,
        "exp": now + (30 * 60)  # 30 minutes to match Go Add(30 * time.Minute)
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=ALGORITHM)

def register_user(db: Session, req: RegisterUserRequest) -> UserResponse:
    # Check if user already exists
    if user_repo.count_by_id(db, req.id) > 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already exists"
        )
    
    hashed_pwd = get_password_hash(req.password)
    now_milli = int(time.time() * 1000)
    
    new_user = User(
        id=req.id,
        role_id=2,  # Default to 'customers' (ID 2)
        username=req.name,
        email=str(req.email),
        password=hashed_pwd,
        company_name=req.company_name,
        region_id=req.region_id,
        created_at=now_milli,
        updated_at=now_milli
    )
    
    # Save user
    user_repo.create(db, new_user)
    db.commit()
    
    # Send event to Kafka
    event_data = {
        "id": new_user.id,
        "username": new_user.username,
        "email": new_user.email,
        "company_name": new_user.company_name,
        "region_id": new_user.region_id or "",
        "role_id": new_user.role_id,
        "created_at": new_user.created_at,
        "updated_at": new_user.updated_at
    }
    user_producer.send_user_event(new_user.id, "CREATE", event_data)
    
    # Return formatted response
    return UserResponse(
        id=new_user.id,
        username=new_user.username,
        role_id=new_user.role_id,
        company_name=new_user.company_name,
        email=new_user.email,
        token="",
        region_id=new_user.region_id,
        created_at=new_user.created_at,
        updated_at=new_user.updated_at
    )

def login_user(db: Session, req: LoginUserRequest) -> UserResponse:
    user = user_repo.find_by_id(db, req.id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    if not verify_password(req.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
        
    token = generate_jwt(user)
    
    # GORM code updates the token or commits transition
    db.commit()
    
    return UserResponse(
        id=user.id,
        username=user.username,
        role_id=user.role_id,
        company_name=user.company_name,
        email=user.email,
        token=token,
        region_id=user.region_id,
        created_at=user.created_at,
        updated_at=user.updated_at
    )

def get_user_from_token(db: Session, token: str) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[ALGORITHM])
        user_id: str = payload.get("id")
        exp: float = payload.get("exp")
        
        if user_id is None or exp is None:
            raise credentials_exception
            
        if int(time.time()) > exp:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception
        
    user = user_repo.find_by_id(db, user_id)
    if user is None:
        raise credentials_exception
    return user

def current_user_profile(db: Session, user_id: str) -> UserResponse:
    user = user_repo.find_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return UserResponse(
        id=user.id,
        username=user.username,
        role_id=user.role_id,
        company_name=user.company_name,
        email=user.email,
        token="",
        region_id=user.region_id,
        created_at=user.created_at,
        updated_at=user.updated_at
    )

def update_user(db: Session, req: UpdateUserRequest, user_id: str) -> UserResponse:
    user = user_repo.find_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
        
    if req.name is not None:
        user.username = req.name
    if req.email is not None:
        user.email = str(req.email)
    if req.company_name is not None:
        user.company_name = req.company_name
    if req.region_id is not None:
        user.region_id = req.region_id
        
    if req.password is not None:
        user.password = get_password_hash(req.password)
        
    user.updated_at = int(time.time() * 1000)
    
    user_repo.update(db, user)
    db.commit()
    
    # Publish update event
    event_data = {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "company_name": user.company_name,
        "region_id": user.region_id or "",
        "role_id": user.role_id,
        "created_at": user.created_at,
        "updated_at": user.updated_at
    }
    user_producer.send_user_event(user.id, "UPDATE", event_data)
    
    return UserResponse(
        id=user.id,
        username=user.username,
        role_id=user.role_id,
        company_name=user.company_name,
        email=user.email,
        token="",
        region_id=user.region_id,
        created_at=user.created_at,
        updated_at=user.updated_at
    )

def logout_user(db: Session, user_id: str) -> bool:
    user = user_repo.find_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # In Go, logout sets user token to empty and publishes event
    event_data = {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "company_name": user.company_name,
        "region_id": user.region_id or "",
        "role_id": user.role_id,
        "created_at": user.created_at,
        "updated_at": user.updated_at
    }
    user_producer.send_user_event(user.id, "LOGOUT", event_data)
    return True
