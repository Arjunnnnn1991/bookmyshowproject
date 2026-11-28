from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import models, oauth2, schema, utlis
from ..database import get_db

router = APIRouter(tags=["Users"])


@router.post("/create_user", status_code=status.HTTP_201_CREATED,
             response_model=schema.UserOut)
def create_user(info: schema.UserCreate, db: Session = Depends(get_db)):
    already = db.query(models.User).filter(models.User.email == info.email).first()
    if already:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="Email already exists")

    user = models.User(
        email=info.email,
        password=utlis.hash_password(info.password),
        designation="user",
    )
    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="Email already exists")

    return user


@router.get("/all_users", response_model=list[schema.UserOut])
def all_users(db: Session = Depends(get_db),
              admin: models.User = Depends(oauth2.require_admin)):
    return db.query(models.User).all()