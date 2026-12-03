
import Link from "next/link";
import {
  HeartPulse,
  CalendarDays,
  Stethoscope,
  ShieldCheck,
  ArrowRight,
} from "lucide-react";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
} from "@/components/ui/card";

import SystemStatus from "@/components/shared/system-status";

const portals = [
  {
    title: "Patient Portal",
    description:
      "Book appointments and manage your upcoming visits.",
    icon: CalendarDays,
    href: "/patient",
  },
  {
    title: "Doctor Portal",
    description:
      "Manage your schedule and patient appointments.",
    icon: Stethoscope,
    href: "/doctor",
  },
  {
    title: "Admin Portal",
    description:
      "Manage doctors, patients and clinic operations.",
    icon: ShieldCheck,
    href: "/admin",
  },
];

export default function Home() {
  return (
    <div className="flex min-h-screen flex-col bg-slate-50">
      <header className="border-b bg-white">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <Link
            href="/"
            className="flex items-center gap-2 text-xl font-bold"
          >
            <HeartPulse className="h-7 w-7 text-teal-600" />
            Smart Clinic
          </Link>

          <nav className="flex items-center gap-3">
            <Button variant="outline" asChild>
              <Link href="/login">Login</Link>
            </Button>

            <Button asChild>
              <Link href="/register">Register</Link>
            </Button>
          </nav>
        </div>
      </header>

      <main className="mx-auto w-full max-w-7xl flex-1 px-6 py-20">
        <section className="mb-16 text-center">
          <span className="rounded-full bg-teal-100 px-4 py-2 text-sm font-medium text-teal-700">
            Healthcare Management Platform
          </span>

          <h1 className="mt-6 text-4xl font-bold tracking-tight text-slate-900 md:text-6xl">
            Healthcare made simple.
          </h1>

          <p className="mx-auto mt-6 max-w-2xl text-lg text-slate-600">
            Book appointments, manage schedules and
            streamline clinic operations in one platform.
          </p>

          <Button size="lg" className="mt-8" asChild>
            <Link href="/register">
              Get started
              <ArrowRight className="ml-2 h-4 w-4" />
            </Link>
          </Button>
        </section>

        <section className="grid gap-6 md:grid-cols-3">
          {portals.map((portal) => (
            <Card
              key={portal.title}
              className="transition-shadow hover:shadow-lg"
            >
              <CardHeader>
                <portal.icon className="mb-4 h-10 w-10 text-teal-600" />

                <CardTitle>{portal.title}</CardTitle>

                <CardDescription>
                  {portal.description}
                </CardDescription>
              </CardHeader>

              <CardContent>
                <Button
                  variant="outline"
                  className="w-full"
                  asChild
                >
                  <Link href={portal.href}>
                    Open portal
                    <ArrowRight className="ml-2 h-4 w-4" />
                  </Link>
                </Button>
              </CardContent>
            </Card>
          ))}
        </section>
      </main>

      <footer className="border-t bg-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-6">
          <p className="text-sm text-slate-500">
            © 2026 Smart Clinic 
          </p>

          <SystemStatus />
        </div>
      </footer>
    </div>
  );
}
