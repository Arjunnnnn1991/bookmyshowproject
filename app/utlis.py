from passlib.context import CryptContext
pwd_context=CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password : str) ->str:## -->is just a type to writew documnentation hint no change i n code
    return pwd_context.hash(password)

def verify(plain_pass:str,hashed_pass) ->bool:
    return pwd_context.verify(plain_pass,hashed_pass)