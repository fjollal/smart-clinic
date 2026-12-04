
"use client";

import { useState, type ReactNode } from "react";

import { DashboardSidebar } from "./dashboard-sidebar";
import { DashboardHeader } from "./dashboard-header";

import {
  Sheet,
  SheetContent,
  SheetTitle,
  SheetDescription,
} from "@/components/ui/sheet";

import type { UserRole } from "@/types/auth";

interface DashboardLayoutProps {
  children: ReactNode;
  role: UserRole;
}

export function DashboardLayout({
  children,
  role,
}: DashboardLayoutProps) {
  const [mobileMenuOpen, setMobileMenuOpen] =
    useState(false);

  return (
    <div className="flex min-h-screen bg-slate-50">

      <div className="sticky top-0 hidden h-screen md:block">
        <DashboardSidebar role={role} />
      </div>

      <Sheet
        open={mobileMenuOpen}
        onOpenChange={setMobileMenuOpen}
      >
        <SheetContent
          side="left"
          className="w-64 p-0"
        >
          <SheetTitle className="sr-only">
            Dashboard navigation
          </SheetTitle>

          <SheetDescription className="sr-only">
            Navigate through your clinic dashboard.
          </SheetDescription>

          <DashboardSidebar
            role={role}
            onNavigate={() => setMobileMenuOpen(false)}
          />
        </SheetContent>
      </Sheet>

      <div className="flex min-w-0 flex-1 flex-col">

        <DashboardHeader
          onMenuClick={() => setMobileMenuOpen(true)}
        />

        <main className="flex-1 p-4 md:p-6">
          {children}
        </main>

      </div>

    </div>
  );
}
