from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from users.schemas import (
    UserLoginSchema,
    UserRegisterSchema,
    UserRefreshTokenSchema
)
from users.models import UserModel
from sqlalchemy import or_, and_
from sqlalchemy.orm import Session
from core.database import get_db
import secrets
from auth.jwt_auth import (
    generate_access_token,
    generate_refresh_token,
    decode_refresh_token,
    get_authenticated_admin
)
from users.models import UserModel, UserType

router = APIRouter(tags=["users"], prefix="/users")


def generate_token(length=32):
    """Generate a secure random token as a string"""
    return secrets.token_hex(length)


@router.post("/login")
async def user_login(request: UserLoginSchema, db: Session = Depends(get_db)):
    user_obj = db.query(UserModel).filter(and_(
        UserModel.username == request.username.lower(),
        UserModel.email == request.email)).first()

    if not user_obj:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="invalid username or password"
        )

    if not user_obj.verify_password(request.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid username or password")

    access_token = generate_access_token(user_obj.id)
    refresh_token = generate_refresh_token(user_obj.id)

    return JSONResponse(
        content={"detail": "user logged in successfuly",
                 "access_token": access_token,
                 "refresh_token": refresh_token}
    )


@router.post("/register")
async def user_register(
    request: UserRegisterSchema,
    db: Session = Depends(get_db)
):
    if db.query(UserModel).filter(
        or_(
            UserModel.username == request.username.lower(),
            UserModel.email == request.email
        )
    ).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="username or email already exists"
        )

    user_obj = UserModel(
        username=request.username.lower(),
        email=request.email,
        usertype=UserType.User
    )

    user_obj.set_password(request.password)

    db.add(user_obj)
    db.commit()

    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"detail": "user registered successfully"})


@router.post("/refresh-token")
async def user_refresh_token(request: UserRefreshTokenSchema):
    user_id = decode_refresh_token(request.token)
    access_token = generate_access_token(user_id)
    return JSONResponse(content={"access_token": access_token})


@router.get("/admin/dashboard")
def admin_dashboard(user: UserModel = Depends(get_authenticated_admin)):
    return {"message": "Welcome to the admin dashboard!",
            "admin": user.username}
