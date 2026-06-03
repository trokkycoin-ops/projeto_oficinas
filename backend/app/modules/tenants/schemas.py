from pydantic import BaseModel
from uuid import UUID
from typing import Optional
from datetime import datetime


class TenantResponse(BaseModel):
    id: UUID
    nome: str
    slug: str
    cnpj: Optional[str] = None
    email: str
    telefone: Optional[str] = None
    whatsapp: Optional[str] = None
    endereco: Optional[dict] = None
    logo_url: Optional[str] = None
    plano: str = "basic"
    status: str = "ativo"
    configuracoes: dict = {}
    created_at: datetime
    updated_at: datetime
