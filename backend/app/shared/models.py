import enum
from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    Column, String, DateTime, Boolean, ForeignKey
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Enum as SQLEnum


class Base(DeclarativeBase):
    pass


class TenantStatus(str, enum.Enum):
    ATIVO = "ativo"
    INATIVO = "inativo"
    SUSPENSO = "suspenso"


class UsuarioRole(str, enum.Enum):
    SUPER_ADMIN = "super_admin"
    OFICINA_ADMIN = "oficina_admin"
    OFICINA_FUNCIONARIO = "oficina_funcionario"
    CLIENTE = "cliente"


class OSStatus(str, enum.Enum):
    AGUARDANDO = "aguardando"
    EM_ANDAMENTO = "em_andamento"
    AGUARDANDO_PECA = "aguardando_peca"
    PAUSADO = "pausado"
    CONCLUIDO = "concluido"
    ENTREGUE = "entregue"
    CANCELADO = "cancelado"


class StatusPagamento(str, enum.Enum):
    PENDENTE = "pendente"
    PAGO = "pago"
    CANCELADO = "cancelado"


class BaseModel(Base):
    __abstract__ = True

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=gen_random_uuid()
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


def gen_random_uuid():
    from uuid import uuid4
    return uuid4()


class Tenant(BaseModel):
    __tablename__ = "tenants"

    nome: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    cnpj: Mapped[str | None] = mapped_column(String(18), unique=True, nullable=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    telefone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    whatsapp: Mapped[str | None] = mapped_column(String(20), nullable=True)
    endereco: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    logo_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    plano: Mapped[str] = mapped_column(String(50), default="basic")
    status: Mapped[TenantStatus] = mapped_column(
        SQLEnum(TenantStatus), default=TenantStatus.ATIVO
    )
    configuracoes: Mapped[dict] = mapped_column(JSONB, default=dict)


class Usuario(BaseModel):
    __tablename__ = "usuarios"

    tenant_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=True
    )
    nome: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    telefone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    cpf: Mapped[str | None] = mapped_column(String(14), nullable=True)
    role: Mapped[UsuarioRole] = mapped_column(
        SQLEnum(UsuarioRole), nullable=False
    )
    avatar_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    ultimo_acesso: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
