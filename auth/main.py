from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
import models, schemas, utils
from auth_database import get_db
from datetime import datetime,timezone, timedelta
from jose import jwt, JWTError
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer


SECERT_KEY = "vrhev2kAqDEKi88MigBovPoZhdlDtLFNw2X0QxmKg-s"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_TIME = 30

# Helper fucntion to takes user data
def create_access_token(data:dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_TIME)
    to_encode.update({"exp": expire})
    encode_jwt = jwt.encode(to_encode, SECERT_KEY, algorithm=ALGORITHM)
    return encode_jwt

app = FastAPI()

# register endpoint
@app.post("/signup")
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # check the user exists
    existing_user = db.query(models.User).filter(models.User.username == user.username).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail= "user exists")

    # hash the password
    hash_password = utils.hash_password(user.password)

    # create new user

    # new_user = models.User(**user.model_dump()) # it wont work out we hashing the password

    ## or below

    new_user = models.User(
        username = user.username,
        email = user.email,
        hashed_password = hash_password,
        role = user.role
    )

    # save user to database
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # return the user(excluding the password)
    return (
        {"username": new_user.username, 
         "email": new_user.email, 
         "role": new_user.role}
         )


#login endpoint
@app.post("/login")
def login_user(form_data: OAuth2PasswordRequestForm = Depends(), db: Session= Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid User")

    if not utils.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Pasword")

    token_data = {"sub": user.username, "role": user.role}
    token = create_access_token(token_data)
    return {"access_token": token, "token_type": "Bearer"}

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
def get_current_user(token: str = Depends(oauth2_scheme)):
    credential_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
    detail= "could not validate user", headers={"WWW-Athenticate": "Bearer"})

    try:
        payload = jwt.decode(token, SECERT_KEY, algorithms=ALGORITHM)
        username: str = payload.get("sub")
        role: str = payload.get("role")
        if username is None or role is None:
            raise credential_exception

    except JWTError:
        raise credential_exception

    return {"username": username, "role": role}

@app.get("/protected")
def protected_route(current_user: dict = Depends(get_current_user)):
    return {"message": f"hello, {current_user["username"]} | You accessed the protected route"}

def required_roles(allowed_roles: list[str]):
    def role_checker(current_user: dict = Depends(get_current_user)):
        user_role = current_user.get("role")
        if user_role not in allowed_roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, 
                                detail= "not enough permission")

        return current_user

    return role_checker

@app.get("/profile")
def profile(current_user: dict = Depends(required_roles(["user", "admin"]))):
    return {"message": f"Profile of {current_user["username"]} ({current_user["role"]})"}

#role based dashborad

@app.get("/user/dashboard")
def user_dashboard(current_user: dict = Depends(required_roles(["user"]))):
    return {"message": "welcome user"}

@app.get("/admin/dashboard")
def user_dashboard(current_user: dict = Depends(required_roles(["admin"]))):
    return {"message": "welcome admin"}


