from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.middleware.tenant import get_tenant_id
from app.middleware.auth import require_roles
from app.modules.seguradoras.schemas import SeguradoraCreate, SeguradoraResponse
from app.shared.models import Seguradora

router = APIRouter()


@router.post("/", response_model=SeguradoraResponse, status_code=201)
async def criar_seguradora(
    payload: SeguradoraCreate,
    tenant_id: str = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles("oficina_admin", "oficina_funcionario")),
):
    seguradora = Seguradora(tenant_id=tenant_id, **payload.dict())
    db.add(seguradora)
    await db.commit()
    await db.refresh(seguradora)
    return seguradora
