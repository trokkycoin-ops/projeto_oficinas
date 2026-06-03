import { createClient } from "@supabase/supabase-js";
import { Usuario } from "@/types";

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL as string;
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY as string;

export const supabase = createClient(supabaseUrl, supabaseAnonKey);

export const signIn = async (email: string, password: string) => {
  const { data, error } = await supabase.auth.signInWithPassword({
    email,
    password,
  });
  return { data, error };
};

export const signOut = async () => {
  const { error } = await supabase.auth.signOut();
  return { error };
};

export const getCurrentUser = async (): Promise<Usuario | null> => {
  const { data } = await supabase.auth.getUser();
  if (!data.user) return null;

  const { data: usuarioRow } = await supabase
    .from("usuarios")
    .select("*")
    .eq("id", data.user.id)
    .single();

  if (!usuarioRow) return null;

  const rawClaims = (data.user.user_metadata?.claims ||
    data.user.app_metadata?.claims ||
    {}) as Record<string, any>;

  return {
    ...usuarioRow,
    tenant_id: rawClaims.tenant_id ?? usuarioRow.tenant_id ?? null,
    role: rawClaims.role ?? usuarioRow.role,
  } as Usuario;
};

export const uploadFoto = async (
  bucket: string,
  path: string,
  file: File,
) => {
  const { data, error } = await supabase.storage
    .from(bucket)
    .upload(path, file, { upsert: true });
  return { data, error };
};

export const getPublicUrl = (bucket: string, path: string) => {
  const { data } = supabase.storage.from(bucket).getPublicUrl(path);
  return data.publicUrl;
};
