from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from ..database import get_db
from .. import models,oauth2,utlis



router=APIRouter()
@router.post("/login")

def login(user_credentials:OAuth2PasswordRequestForm=Depends(),db:Session=Depends(get_db)
        ):
    user=db.query(models.User).filter(models.User.email==user_credentials.username)
    individual=user.first()
    if individual is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="user does not exits")
    
    if not utlis.verify(user_credentials.password,individual.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="invalid paswword")
    data={"user_id": individual.user_id, "email": individual.email,"designation":individual.designation}
    return oauth2.create_access_token(data)

 