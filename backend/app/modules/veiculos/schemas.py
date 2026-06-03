from pydantic import BaseModel, EmailStr
from uuid import UUID
from typing import Optional, Literal
from datetime import datetime


class VeiculoCreate(BaseModel):
    cliente_id: UUID
    placa: str
    marca: Optional[str] = None
    modelo: Optional[str] = None
    ano_fabricacao: Optional[int] = None
    ano_modelo: Optional[int] = None
    cor: Optional[str] = None
    chassi: Optional[str] = None
    renavam: Optional[str] = None
    combustivel: Optional[str] = None
    km_atual: Optional[int] = None
    km_ultima_revisao: Optional[int] = None
    observacoes: Optional[str] = None


class VeiculoUpdate(BaseModel):
    cliente_id: Optional[UUID] = None
    placa: Optional[str] = None
    marca: Optional[str] = None
    modelo: Optional[str] = None
    ano_fabricacao: Optional[int] = None
    ano_modelo: Optional[int] = None
    cor: Optional[str] = None
    combustivel: Optional[str] = None
    km_atual: Optional[int] = None
    km_ultima_revisao: Optional[int] = None
    observacoes: Optional[str] = None


class VeiculoResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    cliente_id: UUID
    placa: str
    marca: Optional[str] = None
    modelo: Optional[str] = None
    ano_fabricacao: Optional[int] = None
    ano_modelo: Optional[int] = None
    cor: Optional[str] = None
    chassi: Optional[str] = None
    renavam: Optional[str] = None
    combustivel: Optional[str] = None
    km_atual: Optional[int] = None
    km_ultima_revisao: Optional[int] = None
    observacoes: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
