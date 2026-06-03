-- =============================================================================
-- MIGRATION: CREATE ALL TABLES — MecânicaPRO
-- Versão: 1.0 | Data: 2026-06-03
-- =============================================================================

-- Drop dependências (para garantir idempotência em dev)
DROP TABLE IF EXISTS lancamentos_financeiros CASCADE;
DROP TABLE IF EXISTS integracoes_bancarias CASCADE;
DROP TABLE IF EXISTS notas_fiscais CASCADE;
DROP TABLE IF EXISTS itens_os CASCADE;
DROP TABLE IF EXISTS checklist_os CASCADE;
DROP TABLE IF EXISTS fotos_os CASCADE;
DROP TABLE IF EXISTS agendamentos CASCADE;
DROP TABLE IF EXISTS ordens_servico CASCADE;
DROP TABLE IF EXISTS veiculos CASCADE;
DROP TABLE IF EXISTS clientes CASCADE;
DROP TABLE IF EXISTS seguradoras CASCADE;
DROP TABLE IF EXISTS usuarios CASCADE;
DROP TABLE IF EXISTS tenants CASCADE;

-- =============================================================================
-- 1. TENANTS (Oficinas)
-- =============================================================================
CREATE TABLE tenants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nome VARCHAR(255) NOT NULL,
    slug VARCHAR(100) UNIQUE NOT NULL,
    cnpj VARCHAR(18) UNIQUE,
    email VARCHAR(255) NOT NULL,
    telefone VARCHAR(20),
    whatsapp VARCHAR(20),
    endereco JSONB,
    logo_url TEXT,
    plano VARCHAR(50) DEFAULT 'basic',
    status VARCHAR(20) DEFAULT 'ativo',
    configuracoes JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ
);

CREATE INDEX idx_tenants_slug ON tenants(slug);
CREATE INDEX idx_tenants_status ON tenants(status);

-- =============================================================================
-- 2. USUÁRIOS
-- =============================================================================
CREATE TABLE usuarios (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    tenant_id UUID REFERENCES tenants(id),
    nome VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    telefone VARCHAR(20),
    cpf VARCHAR(14),
    role VARCHAR(50) NOT NULL,
    avatar_url TEXT,
    ativo BOOLEAN DEFAULT TRUE,
    ultimo_acesso TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ
);

CREATE UNIQUE INDEX idx_usuarios_email ON usuarios(email) WHERE deleted_at IS NULL;
CREATE INDEX idx_usuarios_tenant_role ON usuarios(tenant_id, role);

-- =============================================================================
-- 3. CLIENTES
-- =============================================================================
CREATE TABLE clientes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    usuario_id UUID,
    nome VARCHAR(255) NOT NULL,
    cpf_cnpj VARCHAR(18),
    email VARCHAR(255),
    telefone VARCHAR(20),
    whatsapp VARCHAR(20),
    endereco JSONB,
    data_nascimento DATE,
    observacoes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ
);

CREATE INDEX idx_clientes_tenant_id ON clientes(tenant_id);
CREATE INDEX idx_clientes_cpf_cnpj ON clientes(cpf_cnpj);

-- =============================================================================
-- 4. VEÍCULOS
-- =============================================================================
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
    combustivel VARCHAR(50),
    km_atual INTEGER,
    km_ultima_revisao INTEGER,
    observacoes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ
);

CREATE INDEX idx_veiculos_tenant_id ON veiculos(tenant_id);
CREATE INDEX idx_veiculos_cliente_id ON veiculos(cliente_id);
CREATE INDEX idx_veiculos_placa ON veiculos(placa);

-- =============================================================================
-- 5. SEGURADORAS
-- =============================================================================
CREATE TABLE seguradoras (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    nome VARCHAR(255) NOT NULL,
    cnpj VARCHAR(18),
    contato_nome VARCHAR(255),
    contato_email VARCHAR(255),
    contato_telefone VARCHAR(20),
    observacoes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ
);

CREATE INDEX idx_seguradoras_tenant_id ON seguradoras(tenant_id);

-- =============================================================================
-- 6. ORDENS DE SERVIÇO (OS)
-- =============================================================================
CREATE TABLE ordens_servico (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    numero_os VARCHAR(20) NOT NULL,
    cliente_id UUID NOT NULL REFERENCES clientes(id),
    veiculo_id UUID NOT NULL REFERENCES veiculos(id),
    responsavel_id UUID REFERENCES usuarios(id),
    seguradora_id UUID REFERENCES seguradoras(id),
    status VARCHAR(50) DEFAULT 'aguardando',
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
    numero_sinistro VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ
);

CREATE INDEX idx_ordens_servico_tenant_id ON ordens_servico(tenant_id);
CREATE INDEX idx_ordens_servico_status ON ordens_servico(status);
CREATE INDEX idx_ordens_servico_numero_os ON ordens_servico(numero_os);

-- =============================================================================
-- 7. ITENS DA OS (Serviços e Peças)
-- =============================================================================
CREATE TABLE itens_os (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    os_id UUID NOT NULL REFERENCES ordens_servico(id),
    tipo VARCHAR(20) NOT NULL CHECK (tipo IN ('servico', 'peca')),
    descricao VARCHAR(255) NOT NULL,
    quantidade DECIMAL(10,3) DEFAULT 1,
    valor_unitario DECIMAL(10,2) NOT NULL,
    valor_total DECIMAL(10,2) GENERATED ALWAYS AS (quantidade * valor_unitario) STORED,
    codigo_produto VARCHAR(100),
    fornecedor VARCHAR(255),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_itens_os_os_id ON itens_os(os_id);

-- =============================================================================
-- 8. CHECKLIST DA OS
-- =============================================================================
CREATE TABLE checklist_os (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    os_id UUID NOT NULL REFERENCES ordens_servico(id),
    momento VARCHAR(20) NOT NULL CHECK (momento IN ('entrada', 'saida')),
    item VARCHAR(255) NOT NULL,
    status VARCHAR(20) DEFAULT 'ok' CHECK (status IN ('ok', 'atencao', 'problema', 'nao_verificado')),
    observacao TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_checklist_os_os_id ON checklist_os(os_id);

-- =============================================================================
-- 9. FOTOS DA OS
-- =============================================================================
CREATE TABLE fotos_os (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    os_id UUID NOT NULL REFERENCES ordens_servico(id),
    tipo VARCHAR(50) NOT NULL,
    url TEXT NOT NULL,
    storage_path TEXT NOT NULL,
    descricao TEXT,
    latitude DECIMAL(10,8),
    longitude DECIMAL(11,8),
    tirada_em TIMESTAMPTZ DEFAULT NOW(),
    usuario_id UUID REFERENCES usuarios(id),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_fotos_os_os_id ON fotos_os(os_id);
CREATE INDEX idx_fotos_os_tipo ON fotos_os(tipo);

-- =============================================================================
-- 10. NOTAS FISCAIS
-- =============================================================================
CREATE TABLE notas_fiscais (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    os_id UUID REFERENCES ordens_servico(id),
    tipo VARCHAR(10) NOT NULL CHECK (tipo IN ('NFe', 'NFSe', 'NFCe')),
    numero VARCHAR(20),
    serie VARCHAR(10),
    chave_acesso VARCHAR(44),
    data_emissao TIMESTAMPTZ,
    valor_total DECIMAL(10,2),
    status VARCHAR(50) DEFAULT 'pendente',
    xml_url TEXT,
    pdf_url TEXT,
    dados_fiscais JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_notas_fiscais_os_id ON notas_fiscais(os_id);
CREATE INDEX idx_notas_fiscais_chave ON notas_fiscais(chave_acesso);

-- =============================================================================
-- 11. INTEGRAÇÕES BANCÁRIAS
-- =============================================================================
CREATE TABLE integracoes_bancarias (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    banco VARCHAR(100) NOT NULL,
    tipo_integracao VARCHAR(50),
    credenciais JSONB,
    ultimo_sync TIMESTAMPTZ,
    status VARCHAR(20) DEFAULT 'ativo',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_integracoes_bancarias_tenant_id ON integracoes_bancarias(tenant_id);

-- =============================================================================
-- 12. LANÇAMENTOS FINANCEIROS
-- =============================================================================
CREATE TABLE lancamentos_financeiros (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    os_id UUID REFERENCES ordens_servico(id),
    integracao_bancaria_id UUID REFERENCES integracoes_bancarias(id),
    tipo VARCHAR(20) NOT NULL CHECK (tipo IN ('receita', 'despesa')),
    categoria VARCHAR(100),
    descricao TEXT NOT NULL,
    valor DECIMAL(10,2) NOT NULL,
    data_lancamento DATE NOT NULL,
    data_vencimento DATE,
    data_pagamento DATE,
    status VARCHAR(20) DEFAULT 'pendente',
    forma_pagamento VARCHAR(50),
    banco_conta VARCHAR(100),
    comprovante_url TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_lancamentos_financeiros_tenant_id ON lancamentos_financeiros(tenant_id);
CREATE INDEX idx_lancamentos_financeiros_os_id ON lancamentos_financeiros(os_id);
CREATE INDEX idx_lancamentos_financeiros_data ON lancamentos_financeiros(data_lancamento);

-- =============================================================================
-- 13. AGENDAMENTOS
-- =============================================================================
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

CREATE INDEX idx_agendamentos_tenant_id ON agendamentos(tenant_id);
CREATE INDEX idx_agendamentos_data_hora ON agendamentos(data_hora);
