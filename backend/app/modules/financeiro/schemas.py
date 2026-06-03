from pydantic import BaseModel
from uuid import UUID
from typing import Optional
from datetime import datetime, date


class LancamentoCreate(BaseModel):
    os_id: Optional[UUID] = None
    tipo: str  # receita | despesa
    categoria: Optional[str] = None
    descricao: str
    valor: float
    data_lancamento: date
    data_vencimento: Optional[date] = None
    forma_pagamento: Optional[str] = None
    banco_conta: Optional[str] = None


class LancamentoUpdate(BaseModel):
    categoria: Optional[str] = None
    descricao: Optional[str] = None
    valor: Optional[float] = None
    data_pagamento: Optional[date] = None
    status: Optional[str] = None
    forma_pagamento: Optional[str] = None
    banco_conta: Optional[str] = None


class LancamentoResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    os_id: Optional[UUID] = None
    tipo: str
    categoria: Optional[str] = None
    descricao: str
    valor: float
    data_lancamento: str
    data_vencimento: Optional[str] = None
    data_pagamento: Optional[str] = None
    status: str
    forma_pagamento: Optional[str] = None
    banco_conta: Optional[str] = None
    created_at: Optional[datetime] = None
