
import type { UserRole } from "@/types/auth";

const TOKEN_KEY = "smart_clinic_access_token";

export function setAccessToken(token: string): void {
  if (typeof window !== "undefined") {
    sessionStorage.setItem(TOKEN_KEY, token);
  }
}

export function getAccessToken(): string | null {
  if (typeof window === "undefined") {
    return null;
  }

  return sessionStorage.getItem(TOKEN_KEY);
}

export function removeAccessToken(): void {
  if (typeof window !== "undefined") {
    sessionStorage.removeItem(TOKEN_KEY);
  }
}

export function getDashboardPath(role: UserRole): string {
  switch (role) {
    case "admin":
      return "/admin";

    case "doctor":
      return "/doctor";

    case "patient":
      return "/patient";

    default:
      return "/login";
  }
}