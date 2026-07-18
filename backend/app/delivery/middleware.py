import time
from fastapi import Request, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import jwt

from app.config import settings
from app.model.user_dto import Auth
from app.config.database import get_db

security = HTTPBearer(auto_error=False)
ALGORITHM = "HS256"

def get_current_auth(request: Request) -> Auth:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    token = None
    # 1. Extract from Authorization header
    authorization = request.headers.get("Authorization")
    if authorization:
        if authorization.startswith("Bearer "):
            token = authorization.split(" ")[1]
        else:
            token = authorization
    # 2. Extract from cookies
    elif request.cookies.get("token"):
        token = request.cookies.get("token")
        
    if not token:
        raise credentials_exception
        
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[ALGORITHM])
        user_id: str = payload.get("id")
        role_id: str = payload.get("role")
        exp: float = payload.get("exp")
        
        if user_id is None or role_id is None or exp is None:
            raise credentials_exception
            
        if int(time.time()) > exp:
            raise credentials_exception
            
        return Auth(id=user_id, role_id=str(role_id))
    except jwt.PyJWTError:
        raise credentials_exception

def require_admin_role(auth: Auth = Depends(get_current_auth)) -> Auth:
    if auth.role_id != "1":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Only Administrator is allowed to perform this action"
        )
    return auth

def require_customer_role(auth: Auth = Depends(get_current_auth)) -> Auth:
    # Role '2' is customer, role '1' is admin (customer or admin allowed)
    if auth.role_id not in ["2", "1"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Only registered Customers or Admins are allowed to perform this action"
        )
    return auth

def require_superadmin_role(auth: Auth = Depends(get_current_auth)) -> Auth:
    if auth.role_id != "99":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Only Super Administrator is allowed to perform this action"
        )
    return auth

def require_driver_role(auth: Auth = Depends(get_current_auth)) -> Auth:
    if auth.role_id != "4":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Only Driver is allowed to perform this action"
        )
    return auth
