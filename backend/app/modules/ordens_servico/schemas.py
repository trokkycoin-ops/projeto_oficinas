from pydantic import BaseModel
from uuid import UUID
from typing import Optional, Literal
from datetime import datetime


class OSItemCreate(BaseModel):
    tipo: Literal["servico", "peca"]
    descricao: str
    quantidade: float = 1
    valor_unitario: float
    codigo_produto: Optional[str] = None
    fornecedor: Optional[str] = None


class OSCreate(BaseModel):
    cliente_id: UUID
    veiculo_id: UUID
    tipo_servico: Optional[str] = None
    descricao_problema: Optional[str] = None
    responsavel_id: Optional[UUID] = None
    km_entrada: Optional[int] = None
    previsao_entrega: Optional[datetime] = None
    observacoes_internas: Optional[str] = None
    observacoes_cliente: Optional[str] = None
    itens: list[OSItemCreate] = []


class OSUpdate(BaseModel):
    status: Optional[str] = None
    diagnostico: Optional[str] = None
    km_saida: Optional[int] = None
    valor_mao_obra: Optional[float] = None
    valor_pecas: Optional[float] = None
    valor_desconto: Optional[float] = None
    previsao_entrega: Optional[datetime] = None
    data_conclusao: Optional[datetime] = None
    forma_pagamento: Optional[str] = None
    observacoes_internas: Optional[str] = None
    observacoes_cliente: Optional[str] = None


class OSItemResponse(BaseModel):
    id: UUID
    tipo: str
    descricao: str
    quantidade: float
    valor_unitario: float
    valor_total: float
    codigo_produto: Optional[str] = None
    fornecedor: Optional[str] = None


class OSResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    numero_os: str
    cliente_id: UUID
    veiculo_id: UUID
    responsavel_id: Optional[UUID] = None
    status: str
    tipo_servico: Optional[str] = None
    descricao_problema: Optional[str] = None
    diagnostico: Optional[str] = None
    km_entrada: Optional[int] = None
    km_saida: Optional[int] = None
    previsao_entrega: Optional[datetime] = None
    data_entrada: datetime
    data_conclusao: Optional[datetime] = None
    data_entrega: Optional[datetime] = None
    valor_mao_obra: float
    valor_pecas: float
    valor_desconto: float
    valor_total: float
    forma_pagamento: Optional[str] = None
    status_pagamento: str
    observacoes_internas: Optional[str] = None
    observacoes_cliente: Optional[str] = None
    itens: list[OSItemResponse] = []
    created_at: Optional[datetime] = None
