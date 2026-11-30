from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel

from sqlalchemy import String, ForeignKey, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)

    username: Mapped[str] = mapped_column(String(255), unique=True)
    password: Mapped[str] = mapped_column(String(255))

class UserPrivilege(Base):
    __tablename__ = "users_privileges"

    user_id: Mapped[int]      = mapped_column(ForeignKey("users.id"), primary_key=True)
    privilege_id: Mapped[int] = mapped_column(ForeignKey("privileges.id"), primary_key=True)

class Privilage(Base):
    __tablename__ = "privileges"

    id: Mapped[int]   = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(256), unique=True)

class LoginDTO(BaseModel): 
    username: str
    password: str

db_engine = create_engine("sqlite:///auth.db")

Base.metadata.create_all(db_engine)

# super secret key commited to public repo :)
SECRET_KEY = "01a228a4-e5b9-7249-9e80-59fd745fa298"
ALGORITHM = "HS256"
app = FastAPI()

def create_superadmin():
    with Session(db_engine) as session:
        superadmin = session.query(User).get(1)

        if(superadmin is None):
            superadmin = User()
            superadmin.username = "superadmin"
            superadmin.password = bcrypt.hashpw(b"admin", bcrypt.gensalt())
            session.add(superadmin)
            session.commit()

def verify_jwt(authorization: str | None = Header(default=None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authorization header")

    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=401, detail="Invalid authorization header")

    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

@app.post("/login")
def login(data: LoginDTO):
    with Session(db_engine) as session:
        user = session.query(User).filter(User.username == data.username).first()

    if user is None:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    password = data.password.encode("utf-8")
    hashed_pw = user.password.encode("utf-8") if isinstance(user.password, str) else user.password
    if not bcrypt.checkpw(password, hashed_pw):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    now = datetime.now(timezone.utc)
    payload = {
        "sub": user.username,
        "iat": now,
        "exp": now + timedelta(hours=1),
    }

    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return {"access_token": token, "token_type": "bearer"}

@app.post("/users", status_code=201, dependencies=[Depends(verify_jwt)])
def users(data: LoginDTO):
    with Session(db_engine) as session:
        existing = session.query(User).filter(User.username == data.username).first()
        if existing is not None:
            raise HTTPException(status_code=409, detail="Username already taken")

        hashed_pw = bcrypt.hashpw(data.password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        user = User(username=data.username, password=hashed_pw)
        session.add(user)
        session.commit()
        session.refresh(user)

        return {"id": user.id, "username": user.username}


@app.get("/user_details")
def user_details(payload: dict = Depends(verify_jwt)):
    return payload

create_superadmin() 