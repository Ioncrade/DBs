from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database.connection import get_db
from models.user import User
from schemas.user import UserLogin, UserResponse , UserCreate
from security.secure import verify_password,hash_password


router = APIRouter()

@router.post(
    "/createaccount",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def createaccount(data:UserCreate,db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()

    if user:
        raise HTTPException(
            status_code=409,
            detail="User already exist"
        )

    hashed_pass = hash_password(data.password)
    new__user = User(
        email = data.email,
        hashed_password=hashed_pass
    )

    try:
        db.add(new__user)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="User already exist"
        )

    db.refresh(new__user)

    return new__user
    



@router.post("/login", response_model=UserResponse)
def login(data: UserLogin,db: Session = Depends(get_db)):

    user = db.query(User).filter(User.email == data.email).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not verify_password(data.password,user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    return user
