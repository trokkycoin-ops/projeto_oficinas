import supabase from "./supabase";

export interface Usuario {
  id: string;
  email: string;
  nome: string;
  role: "super_admin" | "oficina_admin" | "oficina_funcionario" | "cliente";
  tenant_id: string | null;
  telefone?: string;
  avatar_url?: string;
}

export interface Tenant {
  id: string;
  nome: string;
  slug: string;
  cnpj?: string;
  email: string;
  telefone?: string;
  whatsapp?: string;
  endereco?: Record<string, any>;
  logo_url?: string;
  plano: "basic" | "pro" | "enterprise";
  status: string;
  configuracoes?: Record<string, any>;
}

export interface Cliente {
  id: string;
  tenant_id: string;
  usuario_id?: string;
  nome: string;
  cpf_cnpj?: string;
  email?: string;
  telefone?: string;
  whatsapp?: string;
  endereco?: Record<string, any>;
  data_nascimento?: string;
  observacoes?: string;
  created_at: string;
}

export interface Veiculo {
  id: string;
  tenant_id: string;
  cliente_id: string;
  placa: string;
  marca?: string;
  modelo?: string;
  ano_fabricacao?: number;
  ano_modelo?: number;
  cor?: string;
  chassi?: string;
  renavam?: string;
  combustivel?: string;
  km_atual?: number;
  km_ultima_revisao?: number;
  observacoes?: string;
}

export type OSStatus =
  | "aguardando"
  | "em_andamento"
  | "aguardando_peca"
  | "pausado"
  | "concluido"
  | "entregue"
  | "cancelado";

export interface OrdemServico {
  id: string;
  tenant_id: string;
  numero_os: string;
  cliente_id: string;
  veiculo_id: string;
  responsavel_id?: string;
  status: OSStatus;
  tipo_servico?: string;
  descricao_problema?: string;
  diagnostico?: string;
  km_entrada?: number;
  km_saida?: number;
  previsao_entrega?: string;
  data_entrada: string;
  data_conclusao?: string;
  data_entrega?: string;
  valor_mao_obra: number;
  valor_pecas: number;
  valor_desconto: number;
  valor_total: number;
  forma_pagamento?: string;
  status_pagamento: string;
  observacoes_internas?: string;
  observacoes_cliente?: string;
  seguradora_id?: string;
  numero_sinistro?: string;
}

export interface ItemOS {
  id: string;
  tenant_id: string;
  os_id: string;
  tipo: "servico" | "peca";
  descricao: string;
  quantidade: number;
  valor_unitario: number;
  valor_total: number;
  codigo_produto?: string;
  fornecedor?: string;
}

export interface FotoOS {
  id: string;
  tenant_id: string;
  os_id: string;
  tipo: string;
  url: string;
  storage_path: string;
  descricao?: string;
  latitude?: number;
  longitude?: number;
  tirada_em: string;
}

export interface Seguradora {
  id: string;
  tenant_id: string;
  nome: string;
  cnpj?: string;
  contato_nome?: string;
  contato_email?: string;
  contato_telefone?: string;
  observacoes?: string;
}

export interface LancamentoFinanceiro {
  id: string;
  tenant_id: string;
  os_id?: string;
  tipo: "receita" | "despesa";
  categoria?: string;
  descricao: string;
  valor: number;
  data_lancamento: string;
  data_vencimento?: string;
  data_pagamento?: string;
  status: string;
  forma_pagamento?: string;
  banco_conta?: string;
}

export interface Agendamento {
  id: string;
  tenant_id: string;
  cliente_id?: string;
  veiculo_id?: string;
  os_id?: string;
  titulo: string;
  data_hora: string;
  duracao_minutos: number;
  status: string;
  observacoes?: string;
}
