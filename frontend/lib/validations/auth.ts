
import { z } from "zod";

export const loginSchema = z.object({
  email: z
    .string()
    .trim()
    .email("Please enter a valid email address")
    .toLowerCase(),

  password: z
    .string()
    .min(1, "Password is required")
    .max(128),
});

export const registerSchema = z
  .object({
    first_name: z
      .string()
      .trim()
      .min(2, "First name must contain at least 2 characters")
      .max(100),

    last_name: z
      .string()
      .trim()
      .min(2, "Last name must contain at least 2 characters")
      .max(100),

    email: z
      .string()
      .trim()
      .email("Please enter a valid email address")
      .toLowerCase(),

    password: z
      .string()
      .min(8, "Password must contain at least 8 characters")
      .max(128)
      .regex(/[A-Z]/, "Password must contain an uppercase letter")
      .regex(/[a-z]/, "Password must contain a lowercase letter")
      .regex(/[0-9]/, "Password must contain a number")
      .regex(
        /[^\p{L}\p{N}\s]/u,
        "Password must contain a special character"
      ),

    confirm_password: z
      .string()
      .min(1, "Please confirm your password"),
  })
  .refine(
    (data) => data.password === data.confirm_password,
    {
      message: "Passwords do not match",
      path: ["confirm_password"],
    }
  );

export type LoginFormValues = z.infer<typeof loginSchema>;

export type RegisterFormValues = z.infer<
  typeof registerSchema
>;