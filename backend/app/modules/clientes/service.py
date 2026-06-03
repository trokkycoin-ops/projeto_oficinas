from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.shared.models import Cliente
from app.middleware.tenant import get_tenant_id


class ClienteService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def listar(self, tenant_id: str, skip: int = 0, limit: int = 20) -> list[Cliente]:
        result = await self.db.execute(
            select(Cliente)
            .where(Cliente.tenant_id == tenant_id, Cliente.deleted_at.is_(None))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def obter(self, tenant_id: str, cliente_id: str) -> Cliente | None:
        result = await self.db.execute(
            select(Cliente).where(
                Cliente.id == cliente_id,
                Cliente.tenant_id == tenant_id,
                Cliente.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def criar(self, tenant_id: str, dados: dict) -> Cliente:
        cliente = Cliente(tenant_id=tenant_id, **dados)
        self.db.add(cliente)
        await self.db.commit()
        await self.db.refresh(cliente)
        return cliente

    async def atualizar(self, tenant_id: str, cliente_id: str, dados: dict) -> Cliente | None:
        cliente = await self.obter(tenant_id, cliente_id)
        if not cliente:
            return None
        for key, value in dados.items():
            if value is not None:
                setattr(cliente, key, value)
        await self.db.commit()
        await self.db.refresh(cliente)
        return cliente

    async def deletar(self, tenant_id: str, cliente_id: str) -> bool:
        from datetime import datetime
        cliente = await self.obter(tenant_id, cliente_id)
        if not cliente:
            return False
        cliente.deleted_at = datetime.utcnow()
        await self.db.commit()
        return True
