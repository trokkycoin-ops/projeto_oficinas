from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.middleware.tenant import get_tenant_id
from app.middleware.auth import require_roles
from app.modules.clientes.schemas import ClienteCreate, ClienteResponse

router = APIRouter()


@router.post("/", response_model=ClienteResponse, status_code=201)
async def criar_cliente(
    payload: ClienteCreate,
    tenant_id: str = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles("oficina_admin", "oficina_funcionario")),
):
    from sqlalchemy.future import select, insert
    from app.shared.models import Cliente
    from uuid import uuid4
    from datetime import datetime

    stmt = insert(Cliente).values(
        id=uuid4(),
        tenant_id=tenant_id,
        **payload.dict(),
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    ).returning(Cliente)
    result = await db.execute(stmt)
    await db.commit()
    return result.scalar_one()


@router.get("/", response_model=list[ClienteResponse])
async def listar_clientes(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    tenant_id: str = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles("oficina_admin", "oficina_funcionario", "cliente")),
):
    from sqlalchemy.future import select
    from app.shared.models import Cliente
    result = await db.execute(
        select(Cliente)
        .where(Cliente.tenant_id == tenant_id, Cliente.deleted_at.is_(None))
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()
