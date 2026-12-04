
import type { ReactNode } from "react";
import { GuestRoute } from "@/components/auth/guest-route";

export default function RegisterLayout({
  children,
}: {
  children: ReactNode;
}) {
  return <GuestRoute>{children}</GuestRoute>;
}
