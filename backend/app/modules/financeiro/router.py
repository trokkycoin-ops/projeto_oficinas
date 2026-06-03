from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.middleware.tenant import get_tenant_id
from app.middleware.auth import require_roles
from app.modules.financeiro.schemas import LancamentoCreate, LancamentoUpdate, LancamentoResponse
from app.shared.models import LancamentoFinanceiro

router = APIRouter()


@router.post("/", response_model=LancamentoResponse, status_code=201)
async def criar_lancamento(
    payload: LancamentoCreate,
    tenant_id: str = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles("oficina_admin", "oficina_funcionario")),
):
    from datetime import datetime
    lancamento = LancamentoFinanceiro(tenant_id=tenant_id, **payload.dict())
    db.add(lancamento)
    await db.commit()
    await db.refresh(lancamento)
    return lancamento


@router.get("/", response_model=list[LancamentoResponse])
async def listar_lancamentos(
    tipo: str = Query("receita"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1),
    tenant_id: str = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles("oficina_admin", "oficina_funcionario", "cliente")),
):
    query = (
        select(LancamentoFinanceiro)
        .where(
            LancamentoFinanceiro.tipo == tipo,
            LancamentoFinanceiro.tenant_id == tenant_id,
            LancamentoFinanceiro.deleted_at.is_(None),
        )
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(query)
    return result.scalars().all()
