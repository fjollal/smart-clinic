
"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";

import { HeartPulse, Loader2 } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { PasswordInput } from "@/components/auth/password-input";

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
import { getApiError } from "@/lib/api-error";

import {
  registerSchema,
  type RegisterFormValues,
} from "@/lib/validations/auth";

export default function RegisterPage() {
  const router = useRouter();
  const { register } = useAuth();

  const [serverError, setServerError] = useState("");

  const form = useForm<RegisterFormValues>({
    resolver: zodResolver(registerSchema),
    defaultValues: {
      first_name: "",
      last_name: "",
      email: "",
      password: "",
      confirm_password: "",
    },
  });

  const isSubmitting = form.formState.isSubmitting;

  async function onSubmit(data: RegisterFormValues) {
    setServerError("");

    try {
      await register({
        first_name: data.first_name,
        last_name: data.last_name,
        email: data.email,
        password: data.password,
      });

      toast.success(
        "Account created successfully. Please sign in."
      );

      router.replace("/login");
    } catch (error) {
      setServerError(
        getApiError(error, "Registration failed")
      );
    }
  }

  return (
    <main className="flex min-h-screen flex-col items-center justify-center bg-slate-50 px-4 py-10">

      <Link href="/" className="mb-8 flex items-center gap-3">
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
            Create an account
          </CardTitle>

          <CardDescription>
            Register to book and manage your appointments.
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

              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">

                <FormField
                  control={form.control}
                  name="first_name"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>First name</FormLabel>

                      <FormControl>
                        <Input
                          placeholder="John"
                          autoComplete="given-name"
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
                  name="last_name"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Last name</FormLabel>

                      <FormControl>
                        <Input
                          placeholder="Doe"
                          autoComplete="family-name"
                          disabled={isSubmitting}
                          {...field}
                        />
                      </FormControl>

                      <FormMessage />
                    </FormItem>
                  )}
                />

              </div>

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
                        placeholder="Create a password"
                        autoComplete="new-password"
                        disabled={isSubmitting}
                        {...field}
                      />
                    </FormControl>

                    <p className="text-xs text-slate-500">
                      At least 8 characters, including uppercase,
                      lowercase, a number and a special character.
                    </p>

                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="confirm_password"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Confirm password</FormLabel>

                    <FormControl>
                      <PasswordInput
                        placeholder="Confirm your password"
                        autoComplete="new-password"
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

                {isSubmitting
                  ? "Creating account..."
                  : "Create account"}
              </Button>

            </form>
          </Form>

          <div className="mt-6 border-t pt-6 text-center text-sm text-slate-600">
            Already have an account?{" "}

            <Link
              href="/login"
              className="font-medium text-teal-600 hover:underline"
            >
              Sign in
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