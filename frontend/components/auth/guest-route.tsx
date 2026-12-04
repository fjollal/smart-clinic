
"use client";

import { useEffect, type ReactNode } from "react";
import { useRouter } from "next/navigation";

import { useAuth } from "@/hooks/use-auth";
import { getDashboardPath } from "@/lib/auth";
import { LoadingScreen } from "@/components/shared/loading-screen";

export function GuestRoute({
  children,
}: {
  children: ReactNode;
}) {
  const router = useRouter();

  const { user, isLoading, isAuthenticated } = useAuth();

  useEffect(() => {
    if (!isLoading && isAuthenticated && user) {
      router.replace(getDashboardPath(user.role));
    }
  }, [user, isLoading, isAuthenticated, router]);

  if (isLoading || isAuthenticated) {
    return <LoadingScreen />;
  }

  return <>{children}</>;
}
