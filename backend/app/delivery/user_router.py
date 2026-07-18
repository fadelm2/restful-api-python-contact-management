from fastapi import APIRouter, Depends, Response, status, Cookie
from sqlalchemy.orm import Session
from app.config.database import get_db
import app.model.user_dto as user_dto
import app.usecase.auth_usecase as auth_usecase
from app.delivery.middleware import get_current_auth
from app.model.dto import WebResponse

router = APIRouter(prefix="/api/users", tags=["Users"])

@router.post("", response_model=WebResponse[user_dto.UserResponse])
def register(user_data: user_dto.RegisterUserRequest, db: Session = Depends(get_db)):
    res = auth_usecase.register_user(db, user_data)
    return WebResponse(data=res)

@router.post("/_login", response_model=WebResponse[user_dto.UserResponse])
@router.post("/_Login", response_model=WebResponse[user_dto.UserResponse])
@router.post("/login", response_model=WebResponse[user_dto.UserResponse])
def login(response: Response, user_data: user_dto.LoginUserRequest, db: Session = Depends(get_db)):
    res = auth_usecase.login_user(db, user_data)
    
    # Set cookie token to match Go controller
    response.set_cookie(
        key="token",
        value=res.token,
        path="/",
        max_age=18000,
        httponly=True,
        secure=False
    )
    return WebResponse(data=res)

@router.delete("", response_model=WebResponse[bool])
@router.delete("/logout", response_model=WebResponse[bool])
def logout(response: Response, auth: user_dto.Auth = Depends(get_current_auth), db: Session = Depends(get_db)):
    res = auth_usecase.logout_user(db, auth.id)
    response.delete_cookie(key="token")
    return WebResponse(data=res)

@router.get("/_current", response_model=WebResponse[user_dto.UserResponse])
@router.get("/current", response_model=WebResponse[user_dto.UserResponse])
def current_user(auth: user_dto.Auth = Depends(get_current_auth), db: Session = Depends(get_db)):
    res = auth_usecase.current_user_profile(db, auth.id)
    return WebResponse(data=res)

@router.patch("/_current", response_model=WebResponse[user_dto.UserResponse])
@router.patch("/current", response_model=WebResponse[user_dto.UserResponse])
def update_user(user_data: user_dto.UpdateUserRequest, auth: user_dto.Auth = Depends(get_current_auth), db: Session = Depends(get_db)):
    res = auth_usecase.update_user(db, user_data, auth.id)
    return WebResponse(data=res)
