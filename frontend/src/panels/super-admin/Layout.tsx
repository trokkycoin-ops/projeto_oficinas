import { Outlet } from "react-router-dom";

export default function SuperAdminLayout({ children }: { children?: React.ReactNode }) {
  return (
    <div className="min-h-screen flex bg-gray-100">
      <aside className="w-64 bg-gray-900 text-white flex flex-col">
        <div className="p-4 text-xl font-bold border-b border-gray-700">
          MecânicaPRO
        </div>
        <nav className="flex-1 p-4 space-y-2">
          <a href="/" className="block px-3 py-2 rounded hover:bg-gray-800 text-sm">Dashboard</a>
          <a href="/" className="block px-3 py-2 rounded hover:bg-gray-800 text-sm">Oficinas</a>
          <a href="/" className="block px-3 py-2 rounded hover:bg-gray-800 text-sm">Planos</a>
          <a href="/" className="block px-3 py-2 rounded hover:bg-gray-800 text-sm">Relatórios</a>
        </nav>
        <div className="p-4 border-t border-gray-700">
          <span className="text-sm text-gray-400">Super Admin</span>
        </div>
      </aside>
      <main className="flex-1 p-6 overflow-auto">{children ?? <Outlet />}</main>
    </div>
  );
}
