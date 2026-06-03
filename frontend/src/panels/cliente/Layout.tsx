import { Outlet } from "react-router-dom";
import { Car, FileText, User, Settings } from "lucide-react";

export default function ClienteLayout({ children }: { children?: React.ReactNode }) {
  return (
    <div className="min-h-screen flex bg-gray-50">
      <aside className="w-60 bg-white border-r flex flex-col">
        <div className="p-4 text-lg font-bold text-slate-800 border-b">Painel do Cliente</div>
        <nav className="flex-1 p-4 space-y-1">
          <SidebarLink href="/" icon={<User size={18} />} label="Meus Veículos" />
          <SidebarLink href="/" icon={<FileText size={18} />} label="Minhas OS" />
          <SidebarLink href="/" icon={<Settings size={18} />} label="Perfil" />
        </nav>
      </aside>
      <main className="flex-1 p-6">{children ?? <Outlet />}</main>
    </div>
  );
}

function SidebarLink({ href, icon, label }: { href: string; icon: React.ReactNode; label: string }) {
  return (
    <a
      href={href}
      className="flex items-center gap-3 px-3 py-2 rounded-md text-sm text-gray-700 hover:bg-gray-100"
    >
      {icon}
      {label}
    </a>
  );
}
