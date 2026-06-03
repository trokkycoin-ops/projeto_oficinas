from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.database import get_db
from app.middleware.tenant import get_tenant_id
from app.middleware.auth import require_roles
from app.modules.veiculos.schemas import VeiculoCreate, VeiculoUpdate, VeiculoResponse
from app.shared.models import Veiculo, Cliente

router = APIRouter()


@router.post("/", response_model=VeiculoResponse, status_code=201)
async def criar_veiculo(
    payload: VeiculoCreate,
    tenant_id: str = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_roles("oficina_admin", "oficina_funcionario")),
):
    cliente = await db.execute(
        select(Cliente).where(Cliente.id == payload.cliente_id, Cliente.tenant_id == tenant_id)
    )
    if not cliente.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Cliente não encontrado")

    veiculo = Veiculo(tenant_id=tenant_id, **payload.dict())
    db.add(veiculo)
    await db.commit()
    await db.refresh(veiculo)
    return veiculo


@router.get("/", response_model=list[VeiculoResponse])
async def listar_veiculos(
    cliente_id: Optional[str] = None,
    tenant_id: str = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_roles("oficina_admin", "oficina_funcionario", "cliente")),
):
    query = select(Veiculo).where(Veiculo.deleted_at.is_(None))
    if cliente_id:
        query = query.where(Veiculo.cliente_id == cliente_id)
    query = query.where(Veiculo.tenant_id == tenant_id)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{veiculo_id}", response_model=VeiculoResponse)
async def obter_veiculo(
    veiculo_id: str,
    tenant_id: str = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_roles("oficina_admin", "oficina_funcionario", "cliente")),
):
    result = await db.execute(
        select(Veiculo).where(Veiculo.id == veiculo_id, Veiculo.deleted_at.is_(None), Veiculo.tenant_id == tenant_id)
    )
    veiculo = result.scalar_one_or_none()
    if not veiculo:
        raise HTTPException(status_code=404, detail="Veículo não encontrado")
    return veiculo


@router.patch("/{veiculo_id}", response_model=VeiculoResponse)
async def atualizar_veiculo(
    veiculo_id: str,
    payload: VeiculoUpdate,
    tenant_id: str = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_roles("oficina_admin", "oficina_funcionario")),
):
    result = await db.execute(
        select(Veiculo).where(Veiculo.id == veiculo_id, Veiculo.tenant_id == tenant_id)
    )
    veiculo = result.scalar_one_or_none()
    if not veiculo:
        raise HTTPException(status_code=404, detail="Veículo não encontrado")
    
    for key, value in payload.dict(exclude_unset=True).items():
        setattr(veiculo, key, value)
    
    await db.commit()
    await db.refresh(veiculo)
    return veiculo


@router.delete("/{veiculo_id}", status_code=204)
async def deletar_veiculo(
    veiculo_id: str,
    tenant_id: str = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_roles("oficina_admin")),
):
    result = await db.execute(
        select(Veiculo).where(Veiculo.id == veiculo_id, Veiculo.tenant_id == tenant_id)
    )
    veiculo = result.scalar_one_or_none()
    if not veiculo:
        raise HTTPException(status_code=404, detail="Veículo não encontrado")
    
    from datetime import datetime
    veiculo.deleted_at = datetime.utcnow()
    await db.commit()
    return None
