import { create } from "zustand";
import { Usuario } from "@/types";

type AuthState = {
  user: Usuario | null;
  isLoading: boolean;
  setUser: (user: Usuario | null) => void;
  setLoading: (loading: boolean) => void;
  logout: () => Promise<void>;
};

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isLoading: true,
  setUser: (user) => set({ user }),
  setLoading: (loading) => set({ isLoading: loading }),
  logout: async () => {
    const { signOut } = await import("@/lib/supabase");
    await signOut();
    set({ user: null });
  },
}));
