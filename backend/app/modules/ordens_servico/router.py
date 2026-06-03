from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select, insert
from app.database import get_db
from app.middleware.tenant import get_tenant_id
from app.middleware.auth import require_roles
from app.modules.ordens_servico.schemas import OSCreate, OSUpdate, OSResponse, OSItemCreate
from app.shared.models import OrdemServico, ItensOS, Cliente, Veiculo

router = APIRouter()


def _generate_numero_os(sequencial: int) -> str:
    from datetime import datetime
    ano = datetime.utcnow().year
    return f"OS-{ano}-{str(sequencial).zfill(5)}"


@router.post("/", response_model=OSResponse, status_code=201)
async def criar_os(
    payload: OSCreate,
    tenant_id: str = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles("oficina_admin", "oficina_funcionario")),
):
    cliente = await db.execute(
        select(Cliente).where(Cliente.id == payload.cliente_id, Cliente.tenant_id == tenant_id)
    )
    if not cliente.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Cliente inválido")

    veiculo = await db.execute(
        select(Veiculo).where(Veiculo.id == payload.veiculo_id, Veiculo.tenant_id == tenant_id)
    )
    if not veiculo.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Veículo inválido")

    seq_result = await db.execute(
        select(OrdemServico).order_by(OrdemServico.created_at.desc()).limit(1)
    )
    ultima_os = seq_result.scalar_one_or_none()
    sequencial = int(ultima_os.numero_os.split("-")[-1]) + 1 if ultima_os else 1
    numero_os = _generate_numero_os(sequencial)

    os = OrdemServico(
        tenant_id=tenant_id,
        numero_os=numero_os,
        cliente_id=payload.cliente_id,
        veiculo_id=payload.veiculo_id,
        status="aguardando",
        tipo_servico=payload.tipo_servico,
        descricao_problema=payload.descricao_problema,
        responsavel_id=payload.responsavel_id,
        km_entrada=payload.km_entrada,
        previsao_entrega=payload.previsao_entrega,
        observacoes_internas=payload.observacoes_internas,
        observacoes_cliente=payload.observacoes_cliente,
        valor_mao_obra=0,
        valor_pecas=0,
        valor_desconto=0,
    )
    db.add(os)
    await db.flush()

    for item_data in payload.itens:
        item = ItensOS(
            tenant_id=tenant_id,
            os_id=os.id,
            **item_data.dict(),
        )
        db.add(item)

    await db.commit()
    await db.refresh(os)
    os.itens = []
    return os


@router.get("/", response_model=list[OSResponse])
async def listar_os(
    status_filter: Optional[str] = Query(None),
    cliente_id: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    tenant_id: str = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles("oficina_admin", "oficina_funcionario", "cliente")),
):
    query = select(OrdemServico).where(OrdemServico.deleted_at.is_(None))
    if status_filter:
        query = query.where(OrdemServico.status == status_filter)
    if cliente_id:
        query = query.where(OrdemServico.cliente_id == cliente_id)
    query = query.where(OrdemServico.tenant_id == tenant_id).offset(skip).limit(limit)
    result = await db.execute(query)
    oss = result.scalars().all()
    for os in oss:
        itens_result = await db.execute(
            select(ItensOS).where(ItensOS.os_id == os.id)
        )
        os.itens = itens_result.scalars().all()
    return oss


@router.get("/{os_id}", response_model=OSResponse)
async def obter_os(
    os_id: str,
    tenant_id: str = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles("oficina_admin", "oficina_funcionario", "cliente")),
):
    result = await db.execute(
        select(OrdemServico).where(OrdemServico.id == os_id, OrdemServico.tenant_id == tenant_id)
    )
    os = result.scalar_one_or_none()
    if not os:
        raise HTTPException(status_code=404, detail="OS não encontrada")

    itens_result = await db.execute(select(ItensOS).where(ItensOS.os_id == os_id))
    os.itens = itens_result.scalars().all()
    return os


@router.patch("/{os_id}", response_model=OSResponse)
async def atualizar_os(
    os_id: str,
    payload: OSUpdate,
    tenant_id: str = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles("oficina_admin", "oficina_funcionario")),
):
    result = await db.execute(
        select(OrdemServico).where(OrdemServico.id == os_id, OrdemServico.tenant_id == tenant_id)
    )
    os = result.scalar_one_or_none()
    if not os:
        raise HTTPException(status_code=404, detail="OS não encontrada")

    for key, value in payload.dict(exclude_none=True).items():
        setattr(os, key, value)

    await db.commit()
    await db.refresh(os)

    itens_result = await db.execute(select(ItensOS).where(ItensOS.os_id == os_id))
    os.itens = itens_result.scalars().all()
    return os
