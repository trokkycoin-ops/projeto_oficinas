import { create } from "zustand";

type TenantState = {
  currentTenantId: string | null;
  setTenant: (tenantId: string) => void;
};

export const useTenantStore = create<TenantState>((set) => ({
  currentTenantId: null,
  setTenant: (tenantId) => set({ currentTenantId: tenantId }),
}));
