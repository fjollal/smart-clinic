
"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";

import { HeartPulse, LogOut } from "lucide-react";
import { toast } from "sonner";

import { useAuth } from "@/hooks/use-auth";
import { navigation } from "@/lib/navigation";
import { getDashboardPath } from "@/lib/auth";
import { Button } from "@/components/ui/button";

import type { UserRole } from "@/types/auth";

interface DashboardSidebarProps {
  role: UserRole;
  onNavigate?: () => void;
}

export function DashboardSidebar({
  role,
  onNavigate,
}: DashboardSidebarProps) {
  const pathname = usePathname();
  const router = useRouter();

  const { logout } = useAuth();

  function handleLogout() {
    logout();
    toast.success("Signed out successfully");
    router.replace("/login");
  }

  return (
    <aside className="flex h-full w-64 flex-col border-r bg-white">

      <div className="flex items-center gap-3 border-b p-6">
        <div className="rounded-lg bg-teal-600 p-2 text-white">
          <HeartPulse className="h-6 w-6" />
        </div>

        <span className="text-lg font-bold text-slate-900">
          Smart Clinic
        </span>
      </div>

      <div className="px-4 pb-2 pt-6 text-xs font-semibold uppercase tracking-wider text-slate-400">
        {role} portal
      </div>

      <nav className="flex-1 space-y-1 px-3">
        {navigation[role].map((item) => {
          const Icon = item.icon;
          const isActive = pathname === item.href;
          const isAvailable =
            item.href === getDashboardPath(role);

          const className = `
            flex items-center gap-3 rounded-lg px-3 py-3
            text-sm font-medium transition-colors
            ${
              isActive
                ? "bg-teal-50 text-teal-700"
                : "text-slate-600 hover:bg-slate-100"
            }
          `;

          if (!isAvailable) {
            return (
              <div
                key={item.href}
                aria-disabled="true"
                title="Coming soon"
                className="flex cursor-not-allowed items-center gap-3 rounded-lg px-3 py-3 text-sm text-slate-400"
              >
                <Icon className="h-5 w-5" />
                {item.label}
              </div>
            );
          }

          return (
            <Link
              key={item.href}
              href={item.href}
              onClick={onNavigate}
              aria-current={isActive ? "page" : undefined}
              className={className}
            >
              <Icon className="h-5 w-5" />
              {item.label}
            </Link>
          );
        })}
      </nav>

      <div className="border-t p-4">
        <Button
          variant="ghost"
          onClick={handleLogout}
          className="w-full justify-start gap-3 text-red-600 hover:bg-red-50 hover:text-red-700"
        >
          <LogOut className="h-5 w-5" />
          Logout
        </Button>
      </div>

    </aside>
  );
}
