
"use client";

import { useEffect, type ReactNode } from "react";
import { useRouter } from "next/navigation";

import { useAuth } from "@/hooks/use-auth";
import { getDashboardPath } from "@/lib/auth";
import { LoadingScreen } from "@/components/shared/loading-screen";

import type { UserRole } from "@/types/auth";

interface ProtectedRouteProps {
  children: ReactNode;
  allowedRoles: UserRole[];
}

export function ProtectedRoute({
  children,
  allowedRoles,
}: ProtectedRouteProps) {
  const router = useRouter();

  const { user, isLoading, isAuthenticated } = useAuth();

  const hasPermission =
    user !== null && allowedRoles.includes(user.role);

  useEffect(() => {
    if (isLoading) {
      return;
    }

    if (!isAuthenticated || !user) {
      router.replace("/login");
      return;
    }

    if (!hasPermission) {
      router.replace(getDashboardPath(user.role));
    }
  }, [
    user,
    isLoading,
    isAuthenticated,
    hasPermission,
    router,
  ]);

  if (isLoading || !isAuthenticated || !hasPermission) {
    return <LoadingScreen />;
  }

  return <>{children}</>;
}
