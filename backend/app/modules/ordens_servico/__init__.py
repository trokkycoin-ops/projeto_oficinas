from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.middleware.tenant import get_tenant_id
from app.middleware.auth import require_roles
from app.modules.fotos.router import router as fotos_router
from app.modules.checklist.router import router as checklist_router
from app.shared.models import FotoOS, ChecklistOS

router = APIRouter()
router.include_router(fotos_router, prefix="/fotos", tags=["Fotos"])
router.include_router(checklist_router, prefix="/checklist", tags=["Checklist"])
