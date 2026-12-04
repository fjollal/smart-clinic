
"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { PasswordInput } from "@/components/auth/password-input";

import { HeartPulse, Loader2 } from "lucide-react";

import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  CardDescription,
} from "@/components/ui/card";

import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";

import { useAuth } from "@/hooks/use-auth";
import { getDashboardPath } from "@/lib/auth";
import { getApiError } from "@/lib/api-error";

import {
  loginSchema,
  type LoginFormValues,
} from "@/lib/validations/auth";

export default function LoginPage() {
  const router = useRouter();
  const { login } = useAuth();

  const [serverError, setServerError] = useState("");

  const form = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: "",
      password: "",
    },
  });

  const isSubmitting = form.formState.isSubmitting;

  async function onSubmit(data: LoginFormValues) {
    setServerError("");

    try {
      const user = await login(data);

      toast.success("Signed in successfully");

      router.replace(getDashboardPath(user.role));
    } catch (error) {
      setServerError(getApiError(error, "Login failed"));
    }
  }

  return (
    <main className="flex min-h-screen flex-col items-center justify-center bg-slate-50 px-4 py-10">

      <Link
        href="/"
        className="mb-8 flex items-center gap-3"
      >
        <div className="rounded-xl bg-teal-600 p-3 text-white">
          <HeartPulse className="h-7 w-7" />
        </div>

        <span className="text-2xl font-bold text-slate-900">
          Smart Clinic
        </span>
      </Link>

      <Card className="w-full max-w-md shadow-sm">

        <CardHeader className="text-center">
          <CardTitle className="text-2xl">
            Welcome back
          </CardTitle>

          <CardDescription>
            Sign in to manage your clinic appointments.
          </CardDescription>
        </CardHeader>

        <CardContent>

          <Form {...form}>
            <form
              onSubmit={form.handleSubmit(onSubmit)}
              className="space-y-5"
              noValidate
            >

              {serverError && (
                <div
                  role="alert"
                  className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700"
                >
                  {serverError}
                </div>
              )}

              <FormField
                control={form.control}
                name="email"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Email address</FormLabel>

                    <FormControl>
                      <Input
                        type="email"
                        placeholder="name@example.com"
                        autoComplete="email"
                        disabled={isSubmitting}
                        {...field}
                      />
                    </FormControl>

                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="password"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Password</FormLabel>

                    <FormControl>
                      <PasswordInput
                        placeholder="Enter your password"
                        autoComplete="current-password"
                        disabled={isSubmitting}
                        {...field}
                      />
                    </FormControl>

                    <FormMessage />
                  </FormItem>
                )}
              />

              <Button
                type="submit"
                disabled={isSubmitting}
                className="w-full bg-teal-600 text-white hover:bg-teal-700"
              >
                {isSubmitting && (
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                )}

                {isSubmitting ? "Signing in..." : "Sign in"}
              </Button>

            </form>
          </Form>

          <div className="mt-6 border-t pt-6 text-center text-sm text-slate-600">
            Don&apos;t have an account?{" "}

            <Link
              href="/register"
              className="font-medium text-teal-600 hover:underline"
            >
              Create an account
            </Link>
          </div>

        </CardContent>
      </Card>

      <p className="mt-8 text-xs text-slate-500">
        © 2026 Smart Clinic. All rights reserved.
      </p>

    </main>
  );
}