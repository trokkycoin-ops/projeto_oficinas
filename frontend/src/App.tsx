import { Routes, Route, Navigate } from "react-router-dom";
import { useAuthStore } from "@/store/authStore";
import ProtectedRoute from "@/components/shared/ProtectedRoute";
import SuperAdminLayout from "@/panels/super-admin/Layout";
import OficinaLayout from "@/panels/oficina/Layout";
import ClienteLayout from "@/panels/cliente/Layout";
import SuperAdminDashboard from "@/panels/super-admin/Dashboard";
import OficinaDashboard from "@/panels/oficina/Dashboard";
import ClienteDashboard from "@/panels/cliente/Dashboard";
import LoginPage from "@/panels/shared/LoginPage";

export default function App() {
  const role = useAuthStore((s) => s.user?.role);
  const isLoading = useAuthStore((s) => s.isLoading);

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-100">
        <p className="text-gray-600">Carregando...</p>
      </div>
    );
  }

  if (!role) {
    return <LoginPage />;
  }

  if (role === "super_admin") {
    return (
      <ProtectedRoute allowedRoles={["super_admin"]}>
        <SuperAdminLayout>
          <Routes>
            <Route path="/" element={<SuperAdminDashboard />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </SuperAdminLayout>
      </ProtectedRoute>
    );
  }

  if (role === "cliente") {
    return (
      <ProtectedRoute allowedRoles={["cliente"]}>
        <ClienteLayout>
          <Routes>
            <Route path="/" element={<ClienteDashboard />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </ClienteLayout>
      </ProtectedRoute>
    );
  }

  return (
    <ProtectedRoute allowedRoles={["oficina_admin", "oficina_funcionario"]}>
      <OficinaLayout>
        <Routes>
          <Route path="/" element={<OficinaDashboard />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </OficinaLayout>
    </ProtectedRoute>
  );
}
