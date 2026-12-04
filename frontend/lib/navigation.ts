
import {
  LayoutDashboard,
  CalendarDays,
  CalendarPlus,
  CalendarClock,
  UserRound,
  Users,
  Stethoscope,
  ClipboardList,
  ChartNoAxesCombined,
  type LucideIcon,
} from "lucide-react";

import type { UserRole } from "@/types/auth";

export interface NavigationItem {
  label: string;
  href: string;
  icon: LucideIcon;
}

export const navigation: Record<UserRole, NavigationItem[]> = {
  patient: [
    {
      label: "Dashboard",
      href: "/patient",
      icon: LayoutDashboard,
    },
    {
      label: "Book appointment",
      href: "/patient/book",
      icon: CalendarPlus,
    },
    {
      label: "My appointments",
      href: "/patient/appointments",
      icon: CalendarDays,
    },
    {
      label: "My profile",
      href: "/patient/profile",
      icon: UserRound,
    },
  ],

  doctor: [
    {
      label: "Dashboard",
      href: "/doctor",
      icon: LayoutDashboard,
    },
    {
      label: "Appointments",
      href: "/doctor/appointments",
      icon: CalendarDays,
    },
    {
      label: "My schedule",
      href: "/doctor/schedule",
      icon: CalendarClock,
    },
    {
      label: "My profile",
      href: "/doctor/profile",
      icon: UserRound,
    },
  ],

  admin: [
    {
      label: "Dashboard",
      href: "/admin",
      icon: LayoutDashboard,
    },
    {
      label: "Doctors",
      href: "/admin/doctors",
      icon: Stethoscope,
    },
    {
      label: "Patients",
      href: "/admin/patients",
      icon: Users,
    },
    {
      label: "Specializations",
      href: "/admin/specializations",
      icon: ClipboardList,
    },
    {
      label: "Appointments",
      href: "/admin/appointments",
      icon: CalendarDays,
    },
    {
      label: "Reports",
      href: "/admin/reports",
      icon: ChartNoAxesCombined,
    },
  ],
};
