from datetime import datetime, timedelta
from jose import jwt
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.config import settings
from app.shared.models import Usuario, UsuarioRole
from app.middleware.auth import get_current_user


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(self, email: str, password: str, nome: str, role: str, tenant_id=None) -> Usuario:
        existing = await self.db.execute(
            select(Usuario).where(Usuario.email == email)
        )
        if existing.scalar_one_or_none():
            raise ValueError("Email já cadastrado")

        from passlib.context import CryptContext
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        hashed_password = pwd_context.hash(password)

        usuario = Usuario(
            email=email,
            nome=nome,
            role=role,
            tenant_id=tenant_id,
        )
        self.db.add(usuario)
        await self.db.flush()

        from supabase import create_client
        supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_ROLE_KEY)
        supabase.auth.admin.create_user({
            "email": email,
            "password": password,
            "user_metadata": {
                "role": role,
                "tenant_id": str(tenant_id) if tenant_id else None,
            },
            "email_confirm": True,
        })

        await self.db.commit()
        await self.db.refresh(usuario)
        return usuario

    def create_access_token(self, user_id: str, role: str, tenant_id: str | None) -> str:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        payload = {
            "sub": user_id,
            "role": role,
            "tenant_id": tenant_id,
            "exp": expire,
        }
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    async def authenticate(self, email: str, password: str) -> Usuario | None:
        from passlib.context import CryptContext
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

        result = await self.db.execute(
            select(Usuario).where(Usuario.email == email, Usuario.ativo == True)
        )
        usuario = result.scalar_one_or_none()
        if not usuario:
            return None

        from supabase import create_client
        supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_ANON_KEY)
        try:
            auth_response = supabase.auth.sign_in_with_password({
                "email": email,
                "password": password,
            })
            if auth_response.error:
                return None
        except Exception:
            return None

        usuario.ultimo_acesso = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(usuario)
        return usuario
