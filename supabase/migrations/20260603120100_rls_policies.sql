-- =============================================================================
-- ROW LEVEL SECURITY (RLS) — MecânicaPRO
-- Política base: cada tenant acessa apenas os seus próprios dados
-- =============================================================================

ALTER TABLE tenants ENABLE ROW LEVEL SECURITY;
ALTER TABLE usuarios ENABLE ROW LEVEL SECURITY;
ALTER TABLE clientes ENABLE ROW LEVEL SECURITY;
ALTER TABLE veiculos ENABLE ROW LEVEL SECURITY;
ALTER TABLE seguradoras ENABLE ROW LEVEL SECURITY;
ALTER TABLE ordens_servico ENABLE ROW LEVEL SECURITY;
ALTER TABLE itens_os ENABLE ROW LEVEL SECURITY;
ALTER TABLE checklist_os ENABLE ROW LEVEL SECURITY;
ALTER TABLE fotos_os ENABLE ROW LEVEL SECURITY;
ALTER TABLE notas_fiscais ENABLE ROW LEVEL SECURITY;
ALTER TABLE integracoes_bancarias ENABLE ROW LEVEL SECURITY;
ALTER TABLE lancamentos_financeiros ENABLE ROW LEVEL SECURITY;
ALTER TABLE agendamentos ENABLE ROW LEVEL SECURITY;

-- =============================================================================
-- SUPER ADMIN — acesso total, ignora RLS
-- =============================================================================
CREATE POLICY "super_admin_full_access_tenants" ON tenants
    FOR ALL USING (
        (auth.jwt() ->> 'role') = 'super_admin'
    );

-- =============================================================================
-- TENANTS — cada oficina vê apenas seus dados
-- =============================================================================
CREATE POLICY "tenant_isolation_tenants" ON tenants
    FOR ALL USING (
        (auth.jwt() ->> 'role') = 'super_admin'
        OR id = (auth.jwt() ->> 'tenant_id')::UUID
    );

CREATE POLICY "tenant_isolation_usuarios" ON usuarios
    FOR ALL USING (
        (auth.jwt() ->> 'role') = 'super_admin'
        OR tenant_id = (auth.jwt() ->> 'tenant_id')::UUID
    );

CREATE POLICY "tenant_isolation_clientes" ON clientes
    FOR ALL USING (
        (auth.jwt() ->> 'role') = 'super_admin'
        OR tenant_id = (auth.jwt() ->> 'tenant_id')::UUID
    );

CREATE POLICY "tenant_isolation_veiculos" ON veiculos
    FOR ALL USING (
        (auth.jwt() ->> 'role') = 'super_admin'
        OR tenant_id = (auth.jwt() ->> 'tenant_id')::UUID
    );

CREATE POLICY "tenant_isolation_seguradoras" ON seguradoras
    FOR ALL USING (
        (auth.jwt() ->> 'role') = 'super_admin'
        OR tenant_id = (auth.jwt() ->> 'tenant_id')::UUID
    );

CREATE POLICY "tenant_isolation_ordens_servico" ON ordens_servico
    FOR ALL USING (
        (auth.jwt() ->> 'role') = 'super_admin'
        OR tenant_id = (auth.jwt() ->> 'tenant_id')::UUID
    );

CREATE POLICY "tenant_isolation_itens_os" ON itens_os
    FOR ALL USING (
        (auth.jwt() ->> 'role') = 'super_admin'
        OR tenant_id = (auth.jwt() ->> 'tenant_id')::UUID
    );

CREATE POLICY "tenant_isolation_checklist_os" ON checklist_os
    FOR ALL USING (
        (auth.jwt() ->> 'role') = 'super_admin'
        OR tenant_id = (auth.jwt() ->> 'tenant_id')::UUID
    );

CREATE POLICY "tenant_isolation_fotos_os" ON fotos_os
    FOR ALL USING (
        (auth.jwt() ->> 'role') = 'super_admin'
        OR tenant_id = (auth.jwt() ->> 'tenant_id')::UUID
    );

CREATE POLICY "tenant_isolation_notas_fiscais" ON notas_fiscais
    FOR ALL USING (
        (auth.jwt() ->> 'role') = 'super_admin'
        OR tenant_id = (auth.jwt() ->> 'tenant_id')::UUID
    );

CREATE POLICY "tenant_isolation_lancamentos" ON lancamentos_financeiros
    FOR ALL USING (
        (auth.jwt() ->> 'role') = 'super_admin'
        OR tenant_id = (auth.jwt() ->> 'tenant_id')::UUID
    );

CREATE POLICY "tenant_isolation_integracoes_bancarias" ON integracoes_bancarias
    FOR ALL USING (
        (auth.jwt() ->> 'role') = 'super_admin'
        OR tenant_id = (auth.jwt() ->> 'tenant_id')::UUID
    );

CREATE POLICY "tenant_isolation_agendamentos" ON agendamentos
    FOR ALL USING (
        (auth.jwt() ->> 'role') = 'super_admin'
        OR tenant_id = (auth.jwt() ->> 'tenant_id')::UUID
    );

-- =============================================================================
-- STORAGE: bucket policiado para upload apenas autenticado
-- =============================================================================

-- Permite INSERT em fotos_os (upload via Supabase Storage)
CREATE POLICY "authenticated_upload_fotos" ON fotos_os
    FOR INSERT WITH CHECK (
        (auth.jwt() ->> 'role') = 'super_admin'
        OR tenant_id = (auth.jwt() ->> 'tenant_id')::UUID
    );

-- =============================================================================
-- HELPER: RLS ignorado para migrations (super_admin bypass)
-- =============================================================================
ALTER TABLE tenants FORCE ROW LEVEL SECURITY;
ALTER TABLE usuarios FORCE ROW LEVEL SECURITY;
ALTER TABLE clientes FORCE ROW LEVEL SECURITY;
ALTER TABLE veiculos FORCE ROW LEVEL SECURITY;
ALTER TABLE seguradoras FORCE ROW LEVEL SECURITY;
ALTER TABLE ordens_servico FORCE ROW LEVEL SECURITY;
ALTER TABLE itens_os FORCE ROW LEVEL SECURITY;
ALTER TABLE checklist_os FORCE ROW LEVEL SECURITY;
ALTER TABLE fotos_os FORCE ROW LEVEL SECURITY;
ALTER TABLE notas_fiscais FORCE ROW LEVEL SECURITY;
ALTER TABLE integracoes_bancarias FORCE ROW LEVEL SECURITY;
ALTER TABLE lancamentos_financeiros FORCE ROW LEVEL SECURITY;
ALTER TABLE agendamentos FORCE ROW LEVEL SECURITY;
