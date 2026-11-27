from __future__ import annotations

import os
import secrets
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Annotated

import jwt
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, File, HTTPException, Response, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyCookie
from jwt import InvalidTokenError
from pwdlib import PasswordHash
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy import DateTime, ForeignKey, String, create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship, sessionmaker

try:
    from .inference import predict_image
except ImportError:
    from inference import predict_image

load_dotenv(Path(__file__).with_name('.env'))

APP_ENV = os.getenv('APP_ENV', 'development').lower()
SECRET_KEY = os.getenv('SECRET_KEY')
if not SECRET_KEY:
    if APP_ENV == 'production':
        raise RuntimeError('SECRET_KEY must be configured in production.')
    SECRET_KEY = secrets.token_urlsafe(48)

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./plantcare.db')
COOKIE_SECURE = os.getenv('COOKIE_SECURE', 'false').lower() == 'true'
COOKIE_NAME = 'leafline_session'
TOKEN_TTL = timedelta(days=7)
ALGORITHM = 'HS256'

engine_options = {'connect_args': {'check_same_thread': False}} if DATABASE_URL.startswith('sqlite') else {}
engine = create_engine(DATABASE_URL, **engine_options)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(80))
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))
    plants: Mapped[list[Plant]] = relationship(back_populates='owner', cascade='all, delete-orphan')


class Plant(Base):
    __tablename__ = 'plants'

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), index=True)
    name: Mapped[str] = mapped_column(String(80))
    crop: Mapped[str] = mapped_column(String(60))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))
    owner: Mapped[User] = relationship(back_populates='plants')


Base.metadata.create_all(bind=engine)
password_hasher = PasswordHash.recommended()
cookie_scheme = APIKeyCookie(name=COOKIE_NAME, auto_error=False)

origins = [origin.strip() for origin in os.getenv(
    'FRONTEND_ORIGINS', 'http://localhost:5173,http://127.0.0.1:5173'
).split(',') if origin.strip()]

app = FastAPI(title='Leafline API', version='0.1.0')
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=['GET', 'POST', 'PATCH', 'DELETE', 'OPTIONS'],
    allow_headers=['Content-Type'],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


Db = Annotated[Session, Depends(get_db)]


class RegisterInput(BaseModel):
    full_name: str = Field(min_length=2, max_length=80)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginInput(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class ProfileInput(BaseModel):
    full_name: str = Field(min_length=2, max_length=80)


class UserOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    email: EmailStr


class PlantInput(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    crop: str = Field(min_length=1, max_length=60)


class PlantOutput(PlantInput):
    model_config = ConfigDict(from_attributes=True)
    id: int


def issue_session(response: Response, user: User) -> None:
    token = jwt.encode(
        {'sub': str(user.id), 'exp': datetime.now(UTC) + TOKEN_TTL},
        SECRET_KEY,
        algorithm=ALGORITHM,
    )
    response.set_cookie(
        COOKIE_NAME,
        token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite='lax',
        max_age=int(TOKEN_TTL.total_seconds()),
        path='/',
    )


def get_current_user(token: Annotated[str | None, Depends(cookie_scheme)], db: Db) -> User:
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Please sign in.')
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload['sub'])
    except (InvalidTokenError, KeyError, TypeError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Your session expired. Please sign in again.')
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Please sign in.')
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


@app.get('/api/health')
def health():
    return {'status': 'ok'}


@app.post('/api/auth/register', response_model=UserOutput, status_code=status.HTTP_201_CREATED)
def register(data: RegisterInput, response: Response, db: Db):
    email = str(data.email).strip().lower()
    user = User(full_name=data.full_name.strip(), email=email, password_hash=password_hasher.hash(data.password))
    if len(user.full_name) < 2:
        raise HTTPException(status_code=422, detail='Enter your name.')
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail='An account with that email already exists.')
    db.refresh(user)
    issue_session(response, user)
    return user


@app.post('/api/auth/login', response_model=UserOutput)
def login(data: LoginInput, response: Response, db: Db):
    email = str(data.email).strip().lower()
    user = db.scalar(select(User).where(User.email == email))
    if user is None or not password_hasher.verify(data.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Email or password is incorrect.')
    issue_session(response, user)
    return user


@app.get('/api/auth/me', response_model=UserOutput)
def current_account(user: CurrentUser):
    return user


@app.post('/api/auth/logout', status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response):
    response.delete_cookie(COOKIE_NAME, path='/', secure=COOKIE_SECURE, httponly=True, samesite='lax')
    response.status_code = status.HTTP_204_NO_CONTENT


@app.patch('/api/auth/profile', response_model=UserOutput)
def update_profile(data: ProfileInput, user: CurrentUser, db: Db):
    full_name = data.full_name.strip()
    if len(full_name) < 2:
        raise HTTPException(status_code=422, detail='Enter your name.')
    user.full_name = full_name
    db.commit()
    db.refresh(user)
    return user


@app.get('/api/plants', response_model=list[PlantOutput])
def list_plants(user: CurrentUser, db: Db):
    return list(db.scalars(select(Plant).where(Plant.owner_id == user.id).order_by(Plant.id.desc())))


@app.post('/api/plants', response_model=PlantOutput, status_code=status.HTTP_201_CREATED)
def add_plant(data: PlantInput, user: CurrentUser, db: Db):
    plant = Plant(owner_id=user.id, name=data.name.strip(), crop=data.crop.strip())
    db.add(plant)
    db.commit()
    db.refresh(plant)
    return plant


@app.delete('/api/plants/{plant_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_plant(plant_id: int, user: CurrentUser, db: Db):
    plant = db.scalar(select(Plant).where(Plant.id == plant_id, Plant.owner_id == user.id))
    if plant is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Plant not found.')
    db.delete(plant)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post('/api/diagnose')
async def diagnose_plant(image: Annotated[UploadFile, File()], user: CurrentUser):
    if image.content_type not in {'image/jpeg', 'image/png'}:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                            detail='Please upload a JPG or PNG image.')

    contents = await image.read(10 * 1024 * 1024 + 1)
    if len(contents) > 10 * 1024 * 1024:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                            detail='This photo is larger than 10 MB. Please choose a smaller image.')
    if not contents:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='The uploaded photo is empty.')

    try:
        return predict_image(contents)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error
    except FileNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(error)) from error
