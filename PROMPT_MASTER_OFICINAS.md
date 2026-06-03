# 🔧 PROMPT MASTER — SISTEMA DE GESTÃO DE OFICINAS (SaaS Multitenant)

> Versão 1.0 | Arquitetura modular, escalável e pronta para produção

---

## 🎯 CONTEXTO GERAL DO PROJETO

Você é um engenheiro sênior full-stack responsável por construir um **SaaS de gestão de oficinas mecânicas** chamado **MecânicaPRO** (ou nome a definir). O sistema é **multitenant**, com isolamento total de dados por oficina, construído com arquitetura modular para evolução contínua.

O sistema possui **3 painéis distintos**:
1. **Painel Super Admin** — O dono do SaaS gerencia todas as oficinas cadastradas
2. **Painel da Oficina** — Cada oficina gerencia seus serviços, clientes e operações
3. **Painel do Cliente** — O cliente da oficina acompanha seus veículos e serviços

---

## 🏗️ STACK TECNOLÓGICA

### Backend
- **Runtime**: Python 3.11+
- **Framework**: FastAPI (async, alta performance)
- **ORM**: SQLAlchemy 2.0 (async) + Alembic para migrations
- **Banco de dados**: Supabase (PostgreSQL gerenciado) com Row Level Security (RLS)
- **Autenticação**: Supabase Auth (JWT) + refresh tokens
- **Storage**: Supabase Storage (imagens, documentos, notas fiscais)
- **Cache**: Redis (via Upstash ou Railway)
- **Background jobs**: Celery + Redis ou Supabase Edge Functions
- **Validação**: Pydantic v2

### Frontend
- **Framework**: React 18 + TypeScript
- **Build tool**: Vite
- **Estado global**: Zustand
- **Requisições**: TanStack Query (React Query v5)
- **Roteamento**: React Router v6
- **UI**: shadcn/ui + Tailwind CSS v3
- **Formulários**: React Hook Form + Zod
- **Tabelas**: TanStack Table v8
- **Gráficos**: Recharts
- **Câmera/upload**: react-webcam + Dropzone

### Infraestrutura
- **Banco/Auth/Storage**: Supabase
- **Deploy Backend**: Railway ou Render
- **Deploy Frontend**: Vercel ou Netlify
- **CI/CD**: GitHub Actions
- **Variáveis de ambiente**: `.env` segregado por ambiente

---

## 🗃️ ARQUITETURA MULTITENANT

### Estratégia de isolamento
Usar **Row Level Security (RLS) no Supabase** com coluna `tenant_id` (UUID) em todas as tabelas de dados. Cada oficina é um tenant isolado.

```sql
-- Política RLS base para todas as tabelas de negócio
CREATE POLICY "tenant_isolation" ON <tabela>
  USING (tenant_id = auth.jwt() ->> 'tenant_id');
```

### Hierarquia de roles
```
super_admin         → acesso total ao sistema
oficina_admin       → acesso total ao tenant da oficina
oficina_funcionario → acesso operacional ao tenant
cliente             → acesso apenas aos próprios dados
```

---

## 🗄️ MODELAGEM COMPLETA DO BANCO DE DADOS

### 1. Tenants (Oficinas)
```sql
CREATE TABLE tenants (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  nome VARCHAR(255) NOT NULL,
  slug VARCHAR(100) UNIQUE NOT NULL,  -- URL amigável
  cnpj VARCHAR(18) UNIQUE,
  email VARCHAR(255) NOT NULL,
  telefone VARCHAR(20),
  whatsapp VARCHAR(20),
  endereco JSONB,  -- {rua, numero, bairro, cidade, estado, cep}
  logo_url TEXT,
  plano VARCHAR(50) DEFAULT 'basic',  -- basic | pro | enterprise
  status VARCHAR(20) DEFAULT 'ativo',
  configuracoes JSONB DEFAULT '{}',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

### 2. Usuários
```sql
CREATE TABLE usuarios (
  id UUID PRIMARY KEY REFERENCES auth.users(id),
  tenant_id UUID REFERENCES tenants(id),
  nome VARCHAR(255) NOT NULL,
  email VARCHAR(255) NOT NULL,
  telefone VARCHAR(20),
  cpf VARCHAR(14),
  role VARCHAR(50) NOT NULL,  -- super_admin | oficina_admin | oficina_funcionario | cliente
  avatar_url TEXT,
  ativo BOOLEAN DEFAULT TRUE,
  ultimo_acesso TIMESTAMPTZ,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

### 3. Clientes das Oficinas
```sql
CREATE TABLE clientes (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id),
  usuario_id UUID REFERENCES usuarios(id),  -- se tiver login
  nome VARCHAR(255) NOT NULL,
  cpf_cnpj VARCHAR(18),
  email VARCHAR(255),
  telefone VARCHAR(20),
  whatsapp VARCHAR(20),
  endereco JSONB,
  data_nascimento DATE,
  observacoes TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

### 4. Veículos
```sql
CREATE TABLE veiculos (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id),
  cliente_id UUID NOT NULL REFERENCES clientes(id),
  placa VARCHAR(10) NOT NULL,
  marca VARCHAR(100),
  modelo VARCHAR(100),
  ano_fabricacao INTEGER,
  ano_modelo INTEGER,
  cor VARCHAR(50),
  chassi VARCHAR(17),
  renavam VARCHAR(11),
  combustivel VARCHAR(50),  -- gasolina | etanol | flex | diesel | elétrico | híbrido
  km_atual INTEGER,
  km_ultima_revisao INTEGER,
  observacoes TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

### 5. Ordens de Serviço (OS)
```sql
CREATE TABLE ordens_servico (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id),
  numero_os VARCHAR(20) NOT NULL,  -- gerado automaticamente: OS-2025-00001
  cliente_id UUID NOT NULL REFERENCES clientes(id),
  veiculo_id UUID NOT NULL REFERENCES veiculos(id),
  responsavel_id UUID REFERENCES usuarios(id),
  status VARCHAR(50) DEFAULT 'aguardando',
  -- Status: aguardando | em_andamento | aguardando_peca | pausado | concluido | entregue | cancelado
  tipo_servico VARCHAR(100),
  descricao_problema TEXT,
  diagnostico TEXT,
  km_entrada INTEGER,
  km_saida INTEGER,
  previsao_entrega TIMESTAMPTZ,
  data_entrada TIMESTAMPTZ DEFAULT NOW(),
  data_conclusao TIMESTAMPTZ,
  data_entrega TIMESTAMPTZ,
  valor_mao_obra DECIMAL(10,2) DEFAULT 0,
  valor_pecas DECIMAL(10,2) DEFAULT 0,
  valor_desconto DECIMAL(10,2) DEFAULT 0,
  valor_total DECIMAL(10,2) GENERATED ALWAYS AS (valor_mao_obra + valor_pecas - valor_desconto) STORED,
  forma_pagamento VARCHAR(50),
  status_pagamento VARCHAR(50) DEFAULT 'pendente',
  observacoes_internas TEXT,
  observacoes_cliente TEXT,
  seguradora_id UUID REFERENCES seguradoras(id),
  numero_sinistro VARCHAR(100),
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

### 6. Itens da OS (Serviços e Peças)
```sql
CREATE TABLE itens_os (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id),
  os_id UUID NOT NULL REFERENCES ordens_servico(id),
  tipo VARCHAR(20) NOT NULL,  -- servico | peca
  descricao VARCHAR(255) NOT NULL,
  quantidade DECIMAL(10,3) DEFAULT 1,
  valor_unitario DECIMAL(10,2) NOT NULL,
  valor_total DECIMAL(10,2) GENERATED ALWAYS AS (quantidade * valor_unitario) STORED,
  codigo_produto VARCHAR(100),
  fornecedor VARCHAR(255),
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

### 7. Checklist da OS
```sql
CREATE TABLE checklist_os (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id),
  os_id UUID NOT NULL REFERENCES ordens_servico(id),
  momento VARCHAR(20) NOT NULL,  -- entrada | saida
  item VARCHAR(255) NOT NULL,
  status VARCHAR(20) DEFAULT 'ok',  -- ok | atencao | problema | nao_verificado
  observacao TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

### 8. Fotos da OS
```sql
CREATE TABLE fotos_os (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id),
  os_id UUID NOT NULL REFERENCES ordens_servico(id),
  tipo VARCHAR(50) NOT NULL,  -- entrada | saida | checklist | dano | km | servico
  url TEXT NOT NULL,
  storage_path TEXT NOT NULL,
  descricao TEXT,
  latitude DECIMAL(10,8),
  longitude DECIMAL(11,8),
  tirada_em TIMESTAMPTZ DEFAULT NOW(),
  usuario_id UUID REFERENCES usuarios(id),
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

### 9. Seguradoras
```sql
CREATE TABLE seguradoras (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id),
  nome VARCHAR(255) NOT NULL,
  cnpj VARCHAR(18),
  contato_nome VARCHAR(255),
  contato_email VARCHAR(255),
  contato_telefone VARCHAR(20),
  observacoes TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

### 10. Notas Fiscais
```sql
CREATE TABLE notas_fiscais (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id),
  os_id UUID REFERENCES ordens_servico(id),
  tipo VARCHAR(10) NOT NULL,  -- NFe | NFSe | NFCe
  numero VARCHAR(20),
  serie VARCHAR(10),
  chave_acesso VARCHAR(44),
  data_emissao TIMESTAMPTZ,
  valor_total DECIMAL(10,2),
  status VARCHAR(50) DEFAULT 'pendente',  -- pendente | emitida | cancelada | rejeitada
  xml_url TEXT,
  pdf_url TEXT,
  dados_fiscais JSONB,  -- CFOP, CST, alíquotas, etc.
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

### 11. Financeiro / Lançamentos
```sql
CREATE TABLE lancamentos_financeiros (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id),
  os_id UUID REFERENCES ordens_servico(id),
  tipo VARCHAR(20) NOT NULL,  -- receita | despesa
  categoria VARCHAR(100),
  descricao TEXT NOT NULL,
  valor DECIMAL(10,2) NOT NULL,
  data_lancamento DATE NOT NULL,
  data_vencimento DATE,
  data_pagamento DATE,
  status VARCHAR(20) DEFAULT 'pendente',  -- pendente | pago | cancelado
  forma_pagamento VARCHAR(50),
  banco_conta VARCHAR(100),
  comprovante_url TEXT,
  integracao_bancaria JSONB,  -- dados do extrato bancário associado
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

### 12. Integrações Bancárias
```sql
CREATE TABLE integracoes_bancarias (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id),
  banco VARCHAR(100) NOT NULL,  -- nome do banco
  tipo_integracao VARCHAR(50),  -- open_banking | ofx | csv | api
  credenciais JSONB,  -- armazenado criptografado
  ultimo_sync TIMESTAMPTZ,
  status VARCHAR(20) DEFAULT 'ativo',
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

### 13. Agendamentos
```sql
CREATE TABLE agendamentos (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id),
  cliente_id UUID REFERENCES clientes(id),
  veiculo_id UUID REFERENCES veiculos(id),
  os_id UUID REFERENCES ordens_servico(id),
  titulo VARCHAR(255) NOT NULL,
  data_hora TIMESTAMPTZ NOT NULL,
  duracao_minutos INTEGER DEFAULT 60,
  status VARCHAR(20) DEFAULT 'agendado',
  observacoes TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

---

## 📁 ESTRUTURA DE PASTAS DO PROJETO

```
mecanicarpo/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── dependencies.py
│   │   ├── middleware/
│   │   │   ├── auth.py
│   │   │   └── tenant.py
│   │   ├── modules/
│   │   │   ├── auth/
│   │   │   │   ├── router.py
│   │   │   │   ├── service.py
│   │   │   │   └── schemas.py
│   │   │   ├── tenants/
│   │   │   ├── clientes/
│   │   │   ├── veiculos/
│   │   │   ├── ordens_servico/
│   │   │   ├── checklist/
│   │   │   ├── fotos/
│   │   │   ├── financeiro/
│   │   │   ├── notas_fiscais/
│   │   │   ├── seguradoras/
│   │   │   ├── agendamentos/
│   │   │   └── relatorios/
│   │   └── shared/
│   │       ├── models.py
│   │       ├── utils.py
│   │       └── storage.py
│   ├── migrations/
│   ├── tests/
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   │   ├── main.tsx
│   │   ├── App.tsx
│   │   ├── lib/
│   │   │   ├── supabase.ts
│   │   │   ├── api.ts
│   │   │   └── utils.ts
│   │   ├── store/
│   │   │   ├── authStore.ts
│   │   │   └── tenantStore.ts
│   │   ├── hooks/
│   │   ├── components/
│   │   │   ├── ui/           ← shadcn/ui components
│   │   │   ├── shared/       ← componentes compartilhados
│   │   │   ├── camera/       ← captura de fotos
│   │   │   └── modals/       ← modais reutilizáveis
│   │   ├── panels/
│   │   │   ├── super-admin/  ← painel do dono do SaaS
│   │   │   ├── oficina/      ← painel da oficina
│   │   │   └── cliente/      ← painel do cliente
│   │   └── types/
│   ├── vite.config.ts
│   ├── tailwind.config.ts
│   └── package.json
│
├── supabase/
│   ├── migrations/
│   ├── seed.sql
│   └── config.toml
│
├── .github/
│   └── workflows/
│       └── deploy.yml
│
└── docker-compose.yml
```

---

## 🔐 MÓDULO DE AUTENTICAÇÃO

### Instruções para implementação:
1. **Login unificado** com seleção automática de painel baseada no `role` do usuário
2. **Supabase Auth** como provedor principal (email/senha, Google OAuth opcional)
3. **JWT com claims customizados**: incluir `tenant_id` e `role` no payload
4. **Middleware de tenant** no FastAPI que injeta o `tenant_id` em todas as requisições
5. **Refresh token** automático no frontend via interceptor do axios/fetch
6. **Proteção de rotas** no React com componente `<ProtectedRoute role={...}>`

```typescript
// Exemplo de ProtectedRoute
const ProtectedRoute = ({ children, allowedRoles }) => {
  const { user, role } = useAuthStore();
  if (!user) return <Navigate to="/login" />;
  if (!allowedRoles.includes(role)) return <Navigate to="/unauthorized" />;
  return children;
};
```

---

## 📱 MÓDULO DE CÂMERA E UPLOAD DE FOTOS

### Funcionalidades obrigatórias:
1. **Captura via câmera do celular** usando `react-webcam` com fallback para upload de arquivo
2. **Compressão automática** de imagens antes do upload (máx 1MB por foto, qualidade 80%)
3. **Captura de geolocalização** e timestamp embutido na foto
4. **Categorização obrigatória**: tipo da foto deve ser selecionado antes de tirar (km_entrada, dano, checklist, km_saida, antes, depois)
5. **Preview antes de confirmar** com opção de refazer
6. **Upload direto para Supabase Storage** com path organizado: `/{tenant_id}/os/{os_id}/{tipo}/{timestamp}.jpg`
7. **Gallery por OS** com visualização em lightbox e opção de download

```typescript
// Estrutura do componente de câmera
<CameraCapture
  osId={os.id}
  tipo="km_entrada"
  onCapture={(url) => handlePhotoSaved(url)}
  onClose={() => setShowCamera(false)}
/>
```

---

## 🏢 PAINEL 1 — SUPER ADMIN

### Páginas e funcionalidades:

**Dashboard**
- Total de oficinas ativas/inativas
- Receita MRR (Monthly Recurring Revenue)
- Gráfico de crescimento de oficinas por mês
- OSs abertas em todo o sistema (agregado)
- Alertas de inadimplência de plano

**Gestão de Oficinas**
- CRUD completo de oficinas/tenants
- Ativação/suspensão de conta
- Visualização de dados de uso (OSs, clientes, storage)
- Impersonation (entrar como a oficina para suporte)
- Histórico de pagamentos de plano

**Planos e Cobrança**
- Gestão de planos (basic/pro/enterprise)
- Limites por plano (OSs/mês, storage, usuários)
- Integração com gateway de pagamento (Stripe ou Pagar.me)

**Relatórios Globais**
- Exportação em CSV/Excel
- Relatório fiscal consolidado

---

## 🔧 PAINEL 2 — OFICINA

### Páginas e funcionalidades:

**Dashboard**
- OSs por status (kanban visual ou gráfico de barras)
- Faturamento do dia / semana / mês
- Veículos na oficina agora
- Próximos agendamentos
- Alertas de OS atrasadas

**Ordens de Serviço**
- Listagem com filtros avançados (status, data, cliente, veículo, responsável)
- Criação de OS com wizard em etapas:
  1. Dados do cliente (busca ou cadastro rápido)
  2. Dados do veículo (busca por placa com API FIPE)
  3. Descrição do problema e serviços
  4. Checklist de entrada + fotos (câmera integrada)
  5. Revisão e confirmação
- Página de detalhes da OS com timeline de status
- Atualização de status com registro de quem/quando
- Modal de seguradora (campos: seguradora, nº sinistro, contato, valor aprovado)
- Modal de nota fiscal (emissão/upload de NF vinculada à OS)
- Impressão de OS em PDF

**Checklist**
- Templates de checklist configuráveis por tipo de serviço
- Checklist de entrada e saída separados
- Campos: item, status (ok/atenção/problema), foto, observação
- Assinatura digital do cliente no checklist de saída

**Clientes**
- CRUD completo
- Histórico de veículos e OSs por cliente
- Envio de notificação por WhatsApp (via API Z-API ou similar)

**Veículos**
- Cadastro com todos os campos técnicos
- Histórico completo de serviços
- Alerta de revisão preventiva

**Financeiro**
- Lançamentos de receitas e despesas
- Conciliação bancária (importação OFX ou integração Open Banking)
- DRE simplificado (Demonstrativo de Resultado)
- Relatório para Imposto de Renda:
  - Total de receitas por período
  - Total de despesas dedutíveis
  - Exportação em formato para contador
- Fluxo de caixa

**Agenda**
- Calendário de agendamentos
- Criação de agendamento vinculado ao cliente/veículo
- Conversão de agendamento em OS

**Configurações da Oficina**
- Dados cadastrais e logo
- Usuários e permissões
- Templates de checklist
- Configurações fiscais (regime tributário, dados para NF)
- Integrações bancárias
- Personalização do painel do cliente

---

## 👤 PAINEL 3 — CLIENTE

### Páginas e funcionalidades:

**Meus Veículos**
- Lista de veículos cadastrados
- Histórico de serviços por veículo
- Alerta de revisão

**Acompanhar OS**
- Status em tempo real da OS atual
- Timeline visual de progresso
- Fotos do antes/durante/depois
- Chat básico com a oficina

**Histórico**
- Todas as OSs anteriores
- Download de notas fiscais
- Checklist assinado

**Perfil**
- Dados pessoais
- Alterar senha

---

## 🔌 INTEGRAÇÕES OBRIGATÓRIAS

### 1. API FIPE (consulta de veículos)
```python
# Endpoint: GET /api/v1/veiculos/consultar-placa/{placa}
# Retorna: marca, modelo, ano, combustível (via API de terceiros)
```

### 2. Via CEP (endereços)
```
GET https://viacep.com.br/ws/{cep}/json/
```

### 3. Open Banking / Extrato Bancário
- Importação de arquivo OFX (padrão universal dos bancos)
- Categorização automática de lançamentos com IA
- Parser Python para OFX → lançamentos financeiros

### 4. WhatsApp (notificações)
- Integração com Z-API ou Evolution API
- Notificações: OS criada, status atualizado, OS pronta para retirada
- Templates configuráveis por oficina

### 5. Nota Fiscal (NFS-e)
- Integração com API de emissor (NFe.io, Focus NFe ou similar)
- Emissão de NFS-e de serviços vinculada à OS
- Armazenamento do XML e PDF no Supabase Storage

### 6. Storage de Fotos (Supabase Storage)
```python
# Organização dos buckets:
# Bucket: oficina-fotos
# Path: /{tenant_id}/os/{os_id}/{tipo}/{uuid}.jpg
```

---

## 📋 INSTRUÇÕES DE IMPLEMENTAÇÃO MODULAR

### Princípios obrigatórios:
1. **Cada módulo é independente**: pasta própria com `router.py`, `service.py`, `schemas.py`, `models.py`
2. **Service layer obrigatório**: nunca chamar o banco diretamente no router
3. **Schemas de entrada/saída separados**: `CreateSchema`, `UpdateSchema`, `ResponseSchema`
4. **Tenant sempre injetado via dependency injection**, nunca passado pelo cliente
5. **Versionamento de API**: prefixo `/api/v1/`
6. **Documentação automática**: FastAPI gera Swagger em `/docs`
7. **Testes unitários por módulo** em `tests/`
8. **Variáveis de ambiente** nunca hardcoded, sempre via `config.py` com Pydantic Settings

### Padrão de módulo FastAPI:
```python
# modules/clientes/router.py
router = APIRouter(prefix="/clientes", tags=["Clientes"])

@router.get("/", response_model=List[ClienteResponse])
async def listar_clientes(
    tenant_id: UUID = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_db),
    service: ClienteService = Depends()
):
    return await service.listar(tenant_id=tenant_id)
```

### Padrão de componente React:
```typescript
// Estrutura obrigatória de cada feature no frontend
features/
  clientes/
    components/     ← componentes específicos
    hooks/          ← useClientes, useCreateCliente
    types.ts        ← tipos TypeScript
    api.ts          ← chamadas à API
    index.tsx       ← página principal
```

---

## 🚀 ORDEM DE IMPLEMENTAÇÃO (SPRINTS)

### Sprint 1 — Fundação
- [ ] Setup Supabase (projeto, Auth, Storage, RLS)
- [ ] Backend: FastAPI base + autenticação + middleware tenant
- [ ] Frontend: estrutura + roteamento + stores + layout base
- [ ] Login/logout com redirecionamento por role

### Sprint 2 — Core da Oficina
- [ ] CRUD de clientes
- [ ] CRUD de veículos
- [ ] Criação e listagem de OS
- [ ] Upload de fotos com câmera

### Sprint 3 — Operações
- [ ] Checklist de entrada/saída
- [ ] Atualização de status de OS
- [ ] Módulo de fotos completo (gallery, lightbox)
- [ ] Modal de seguradora

### Sprint 4 — Financeiro
- [ ] Lançamentos financeiros
- [ ] Importação OFX
- [ ] Relatório para IR
- [ ] Modal de nota fiscal + upload

### Sprint 5 — Painel do Cliente + Super Admin
- [ ] Portal do cliente (acompanhamento de OS)
- [ ] Painel Super Admin
- [ ] Gestão de planos e tenants

### Sprint 6 — Integrações e Polimento
- [ ] API FIPE para consulta de veículos
- [ ] Notificações WhatsApp
- [ ] Integração NFS-e
- [ ] Agendamento
- [ ] PWA (Progressive Web App) para uso mobile

---

## ⚙️ VARIÁVEIS DE AMBIENTE NECESSÁRIAS

```env
# Supabase
SUPABASE_URL=
SUPABASE_ANON_KEY=
SUPABASE_SERVICE_ROLE_KEY=

# Backend
DATABASE_URL=postgresql+asyncpg://...
SECRET_KEY=
ALGORITHM=HS256

# Storage
SUPABASE_BUCKET_FOTOS=oficina-fotos

# WhatsApp
ZAPI_TOKEN=
ZAPI_INSTANCE=

# Nota Fiscal
NFEIO_API_KEY=

# Redis
REDIS_URL=

# CORS
ALLOWED_ORIGINS=https://app.mecanicarpo.com.br
```

---

## 📐 REGRAS GERAIS DE QUALIDADE

- Todas as respostas da API devem seguir o padrão: `{ data, message, success, pagination? }`
- Erros devem retornar `{ success: false, error: { code, message, details } }`
- Datas sempre em ISO 8601 UTC
- Valores monetários sempre em centavos no banco, formatados no frontend
- Soft delete em todas as entidades principais (campo `deleted_at`)
- Audit log em ações críticas (quem, o quê, quando)
- Compressão de imagens antes do upload (máx 1MB)
- Rate limiting na API (100 req/min por tenant)
- Paginação obrigatória em todos os endpoints de listagem

---

## 🧩 PROMPT DE EXECUÇÃO POR MÓDULO

Ao implementar cada módulo, use este prompt filho:

> "Implemente o módulo **[NOME DO MÓDULO]** do sistema MecânicaPRO seguindo estritamente a arquitetura definida no PROMPT MASTER. O módulo deve conter: model SQLAlchemy, schemas Pydantic, service layer, router FastAPI e componentes React com hooks e tipagem TypeScript. Aplique RLS multitenant, validações de entrada e trate todos os erros. O código deve ser production-ready, sem TODOs pendentes."

---

*PROMPT MASTER gerado para o projeto MecânicaPRO — Sistema SaaS de Gestão de Oficinas*
*Versão 1.0 — Junho 2025*
