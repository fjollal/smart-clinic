
"use client";

import { Menu } from "lucide-react";

import { useAuth } from "@/hooks/use-auth";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";

interface DashboardHeaderProps {
  onMenuClick: () => void;
}

export function DashboardHeader({
  onMenuClick,
}: DashboardHeaderProps) {
  const { user } = useAuth();

  const initials = user?.email
    .slice(0, 2)
    .toUpperCase();

  return (
    <header className="flex min-h-16 items-center justify-between border-b bg-white px-4 md:px-6">

      <div className="flex items-center gap-3">

        <Button
          variant="ghost"
          size="icon"
          onClick={onMenuClick}
          aria-label="Open navigation"
          className="md:hidden"
        >
          <Menu className="h-5 w-5" />
        </Button>

        <h1 className="font-semibold text-slate-900">
          Dashboard
        </h1>

      </div>

      <div className="flex items-center gap-3">

        <div className="hidden text-right sm:block">
          <p className="text-sm font-medium text-slate-900">
            {user?.email}
          </p>

          <Badge
            variant="secondary"
            className="capitalize"
          >
            {user?.role}
          </Badge>
        </div>

        <div className="flex h-10 w-10 items-center justify-center rounded-full bg-teal-100 text-sm font-semibold text-teal-700">
          {initials}
        </div>

      </div>

    </header>
  );
}
