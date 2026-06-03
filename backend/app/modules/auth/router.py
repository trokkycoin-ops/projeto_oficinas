from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.database import get_db
from app.middleware.auth import get_current_user
from app.config import settings
from app.modules.auth.schemas import (
    LoginRequest, RegisterRequest, TokenResponse, MessageResponse
)
from app.modules.auth.service import AuthService
from app.shared.models import Usuario, UsuarioRole

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
async def login(
    payload: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    usuario = await service.authenticate(payload.email, payload.password)
    if not usuario:
        raise HTTPException(status_code=401, detail="Credenciais inválidas")

    access_token = service.create_access_token(
        user_id=str(usuario.id),
        role=usuario.role.value,
        tenant_id=str(usuario.tenant_id) if usuario.tenant_id else None,
    )
    return TokenResponse(
        access_token=access_token,
        user_id=usuario.id,
        role=usuario.role.value,
        tenant_id=usuario.tenant_id,
    )


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    if payload.role not in [r.value for r in UsuarioRole]:
        raise HTTPException(status_code=400, detail="Role inválida")

    if payload.role == "cliente" and not payload.tenant_id:
        raise HTTPException(status_code=400, detail="tenant_id obrigatório para clientes")

    service = AuthService(db)
    try:
        usuario = await service.register(
            email=payload.email,
            password=payload.password,
            nome=payload.nome,
            role=payload.role,
            tenant_id=payload.tenant_id,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    access_token = service.create_access_token(
        user_id=str(usuario.id),
        role=usuario.role.value,
        tenant_id=str(usuario.tenant_id) if usuario.tenant_id else None,
    )
    return TokenResponse(
        access_token=access_token,
        user_id=usuario.id,
        role=usuario.role.value,
        tenant_id=usuario.tenant_id,
    )


@router.get("/me", response_model=dict)
async def me(current_user: Usuario = Depends(get_current_user)):
    return {
        "id": str(current_user.id),
        "email": current_user.email,
        "nome": current_user.nome,
        "role": current_user.role.value,
        "tenant_id": str(current_user.tenant_id) if current_user.tenant_id else None,
    }
