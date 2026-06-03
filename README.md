# MecânicaPRO

Sistema SaaS de Gestão de Oficinas Mecânicas.

## Stack

- **Backend**: FastAPI + SQLAlchemy 2.0 + Supabase
- **Frontend**: React + TypeScript + Vite + TailwindCSS
- **Banco**: Supabase (PostgreSQL com RLS)
- **Infra**: Docker Compose

## Setup Rápido

```bash
# Backend
cd backend
cp .env.example .env
# edite .env com suas credenciais Supabase
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Frontend
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

## Documentação

- Arquitetura completa em `PROMPT_MASTER_OFICINAS.md`
- API: http://localhost:8000/docs
