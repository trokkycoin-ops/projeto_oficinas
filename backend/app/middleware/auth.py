from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.config import settings
from app.database import get_db
from app.shared.models import Usuario

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> Usuario:
    credentials_exception = {"error": "Could not validate credentials"}
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        user_id: str = payload.get("sub")
        tenant_id: str = payload.get("tenant_id")
        role: str = payload.get("role")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    result = await db.execute(
        select(Usuario).where(Usuario.id == user_id, Usuario.ativo == True)
    )
    user = result.scalar_one_or_none()
    if user is None:
        raise credentials_exception

    user._tenant_id = tenant_id
    user._role = role
    return user


def require_roles(*allowed_roles: str):
    async def checker(current_user: Usuario = Depends(get_current_user)):
        if current_user._role not in allowed_roles:
            from fastapi import HTTPException
            raise HTTPException(status_code=403, detail="Role not allowed")
        return current_user
    return checker
