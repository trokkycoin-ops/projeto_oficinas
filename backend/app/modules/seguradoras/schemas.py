from pydantic import BaseModel
from uuid import UUID
from typing import Optional
from datetime import datetime


class SeguradoraCreate(BaseModel):
    nome: str
    cnpj: Optional[str] = None
    contato_nome: Optional[str] = None
    contato_email: Optional[str] = None
    contato_telefone: Optional[str] = None
    observacoes: Optional[str] = None


class SeguradoraResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    nome: str
    cnpj: Optional[str] = None
    contato_nome: Optional[str] = None
    contato_email: Optional[str] = None
    contato_telefone: Optional[str] = None
    observacoes: Optional[str] = None
    created_at: Optional[datetime] = None
