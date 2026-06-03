from pydantic import BaseModel, EmailStr
from uuid import UUID
from typing import Literal


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    nome: str
    role: Literal["oficina_admin", "oficina_funcionario", "cliente"]
    tenant_id: UUID | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: UUID
    role: str
    tenant_id: UUID | None


class UserResponse(BaseModel):
    id: UUID
    email: str
    nome: str
    role: str
    tenant_id: UUID | None
    telefone: str | None


class MessageResponse(BaseModel):
    message: str
