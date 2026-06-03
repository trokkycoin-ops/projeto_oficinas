from pydantic import BaseModel, EmailStr
from uuid import UUID
from typing import Optional
from datetime import datetime


class ClienteCreate(BaseModel):
    nome: str
    cpf_cnpj: Optional[str] = None
    email: Optional[EmailStr] = None
    telefone: Optional[str] = None
    whatsapp: Optional[str] = None
    endereco: Optional[dict] = None
    data_nascimento: Optional[str] = None
    observacoes: Optional[str] = None


class ClienteUpdate(BaseModel):
    nome: Optional[str] = None
    cpf_cnpj: Optional[str] = None
    email: Optional[EmailStr] = None
    telefone: Optional[str] = None
    whatsapp: Optional[str] = None
    endereco: Optional[dict] = None
    data_nascimento: Optional[str] = None
    observacoes: Optional[str] = None


class ClienteResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    usuario_id: Optional[UUID] = None
    nome: str
    cpf_cnpj: Optional[str] = None
    email: Optional[str] = None
    telefone: Optional[str] = None
    whatsapp: Optional[str] = None
    endereco: Optional[dict] = None
    data_nascimento: Optional[str] = None
    observacoes: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
