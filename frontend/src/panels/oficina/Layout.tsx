import { Outlet } from "react-router-dom";
import { LayoutDashboard, Users, Car, ClipboardList, Calendar, DollarSign, Settings, LogOut } from "lucide-react";

export default function OficinaLayout({ children }: { children?: React.ReactNode }) {
  return (
    <div className="min-h-screen flex bg-gray-100">
      <aside className="w-64 bg-slate-800 text-white flex flex-col">
        <div className="p-4 text-xl font-bold border-b border-slate-700">MecânicaPRO</div>
        <nav className="flex-1 p-4 space-y-1">
          <SidebarLink href="/" icon={<LayoutDashboard size={18} />} label="Dashboard" />
          <SidebarLink href="/" icon={<ClipboardList size={18} />} label="Ordens de Serviço" />
          <SidebarLink href="/" icon={<Car size={18} />} label="Veículos" />
          <SidebarLink href="/" icon={<Users size={18} />} label="Clientes" />
          <SidebarLink href="/" icon={<Calendar size={18} />} label="Agenda" />
          <SidebarLink href="/" icon={<DollarSign size={18} />} label="Financeiro" />
          <SidebarLink href="/" icon={<Settings size={18} />} label="Configurações" />
        </nav>
        <div className="p-4 border-t border-slate-700">
          <button className="flex items-center gap-2 text-sm text-gray-400 hover:text-white">
            <LogOut size={16} /> Sair
          </button>
        </div>
      </aside>
      <main className="flex-1 p-6 overflow-auto">{children ?? <Outlet />}</main>
    </div>
  );
}

function SidebarLink({ href, icon, label }: { href: string; icon: React.ReactNode; label: string }) {
  return (
    <a
      href={href}
      className="flex items-center gap-3 px-3 py-2 rounded-md text-sm text-gray-300 hover:bg-slate-700 hover:text-white transition"
    >
      {icon}
      {label}
    </a>
  );
}
