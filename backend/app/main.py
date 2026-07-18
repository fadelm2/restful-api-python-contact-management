import time
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy.orm import Session

from app.config.database import engine, SessionLocal, Base
from app.entity.models import Role, User, Region
from app.usecase.auth_usecase import get_password_hash
import app.delivery.user_router as user_router
import app.delivery.contact_router as contact_router
import app.delivery.address_router as address_router

# Auto-generate DB schemas
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Clean Architecture Contact API",
    description="Go-to-Python Clean Architecture API matching Go Fiber design",
    version="1.0.0"
)

# CORS configurations
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception handlers for standard Go-style WebResponse formatting
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"errors": exc.detail}
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors_list = []
    for err in exc.errors():
        loc = ".".join(str(l) for l in err.get("loc", []))
        msg = err.get("msg", "invalid value")
        errors_list.append(f"{loc}: {msg}")
    
    errors_str = "; ".join(errors_list)
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"errors": errors_str}
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"errors": f"Internal Server Error: {str(exc)}"}
    )

# Include delivery routers
app.include_router(user_router.router)
app.include_router(contact_router.router)
app.include_router(address_router.router)

# Seed database on startup
@app.on_event("startup")
def seed_database():
    db: Session = SessionLocal()
    try:
        # 1. Seed Roles
        roles_to_seed = [
            (1, "admin", "Admin"),
            (2, "customers", "customers"),
            (3, "technician", "readuser aktif"),
            (4, "driver", "readuser aktif"),
            (5, "karyawan", "readuser aktif"),
            (8, "manager", "manage team and approve tasks"),
            (9, "supervisor", "monitor operational activities"),
            (10, "support", "handle customer support and tickets"),
            (16, "finance", "financial and billing access"),
            (17, "hr", "human resource management"),
            (50, "nonaktif", "user not aktif"),
            (99, "superadmin", "Admin")
        ]
        
        for r_id, name, desc in roles_to_seed:
            existing_role = db.query(Role).filter(Role.id == r_id).first()
            if not existing_role:
                db.add(Role(id=r_id, name=name, description=desc))
        db.commit()
        
        # 2. Seed default users
        default_pwd = get_password_hash("123457")
        now_milli = int(time.time() * 1000)
        
        users_to_seed = [
            ("noc1", 1, "admin_user", "admin@greenet.com", "GREENET"),
            ("admin1", 1, "admin_user", "user@greenet.com", "GREENET"),
            ("teknisi1", 3, "teknisi", "mod@greenet.com", "GREENET"),
            ("driver1", 4, "driver", "mod@greenet.com", "GREENET"),
            ("superadmin", 99, "superadmin", "user@greenet.com", "GREENET"),
            ("customers", 2, "admin_user", "user@greenet.com", "GREENET")
        ]
        
        for u_id, role_id, username, email, company in users_to_seed:
            existing_user = db.query(User).filter(User.id == u_id).first()
            if not existing_user:
                db.add(User(
                    id=u_id,
                    role_id=role_id,
                    username=username,
                    email=email,
                    password=default_pwd,
                    company_name=company,
                    region_id=None,
                    created_at=now_milli,
                    updated_at=now_milli
                ))
        db.commit()
        print("Database seeding completed successfully.")
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()

@app.get("/")
def read_root():
    return {
        "message": "Welcome to the Clean Architecture Go-style Contact API",
        "documentation": "/docs"
    }
