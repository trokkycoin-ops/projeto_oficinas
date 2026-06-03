from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.middleware.auth import get_current_user


async def get_tenant_id(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user),
) -> str:
    return current_user._tenant_id


async def get_current_tenant_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user),
):
    return current_user
