from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.database import get_db
from app.middleware.auth import require_roles
from app.modules.tenants.schemas import TenantResponse
from app.shared.models import Tenant

router = APIRouter()


@router.get("/", response_model=list[TenantResponse])
async def listar_tenants(
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles("super_admin")),
):
    result = await db.execute(
        select(Tenant).where(Tenant.deleted_at.is_(None))
    )
    return result.scalars().all()


@router.get("/{tenant_id}", response_model=TenantResponse)
async def obter_tenant(
    tenant_id,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_roles("super_admin", "oficina_admin", "oficina_funcionario")),
):
    result = await db.execute(
        select(Tenant).where(Tenant.id == tenant_id, Tenant.deleted_at.is_(None))
    )
    tenant = result.scalar_one_or_none()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado")
    return tenant
