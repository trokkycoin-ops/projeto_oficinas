from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.modules.auth.router import router as auth_router
from app.modules.tenants.router import router as tenants_router
from app.modules.clientes.router import router as clientes_router
from app.modules.veiculos.router import router as veiculos_router
from app.modules.ordens_servico.router import router as os_router
from app.modules.fotos.router import router as fotos_router
from app.modules.financeiro.router import router as financeiro_router
from app.modules.agendamentos.router import router as agendamentos_router


app = FastAPI(
    title="MecânicaPRO API",
    description="Sistema SaaS de Gestão de Oficinas Mecânicas",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "mecanicapro-api", "version": "1.0.0"}


app.include_router(auth_router)
app.include_router(tenants_router)
app.include_router(clientes_router)
app.include_router(veiculos_router)
app.include_router(os_router)
app.include_router(fotos_router)
app.include_router(financeiro_router)
app.include_router(agendamentos_router)
