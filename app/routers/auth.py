from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from .. import models, oauth2, schema, utlis
from ..database import get_db

router = APIRouter(tags=["Authentication"])


@router.post("/login", response_model=schema.Token)
def login(user_credentials: OAuth2PasswordRequestForm = Depends(),
          db: Session = Depends(get_db)):
    user = (db.query(models.User)
              .filter(models.User.email == user_credentials.username)
              .first())

    # one message for both "no such email" and "wrong password"
    if user is None or not utlis.verify(user_credentials.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid credentials",
                            headers={"WWW-Authenticate": "Bearer"})

    access_token = oauth2.create_access_token({"user_id": user.user_id})
    return {"access_token": access_token, "token_type": "bearer"}