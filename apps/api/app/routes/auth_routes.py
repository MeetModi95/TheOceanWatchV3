from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
import hashlib
import secrets

from ..core.auth_store import load_users, save_users

router = APIRouter()


class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


@router.post("/register")
def register(payload: RegisterRequest):
    users = load_users()

    existing_user = next((u for u in users if u["email"] == payload.email), None)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = {
        "name": payload.name,
        "email": payload.email,
        "password_hash": hash_password(payload.password),
    }

    users.append(new_user)
    save_users(users)

    return {
        "message": "User registered successfully",
        "user": {
            "name": payload.name,
            "email": payload.email,
        },
    }


@router.post("/login")
def login(payload: LoginRequest):
    users = load_users()

    user = next((u for u in users if u["email"] == payload.email), None)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if user["password_hash"] != hash_password(payload.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    return {
        "message": "Login successful",
        "token": secrets.token_hex(16),
        "user": {
            "name": user["name"],
            "email": user["email"],
        },
    }