
function requiredEnv(name: string): string {
  const value = process.env[name];

  if (!value) {
    throw new Error(
      `Missing required environment variable: ${name}`
    );
  }

  return value;
}

export const users = {
  patient: {
    email: requiredEnv("E2E_PATIENT_EMAIL"),
    password: requiredEnv("E2E_PATIENT_PASSWORD"),
    role: "patient",
    dashboard: "/patient",
  },

  doctor: {
    email: requiredEnv("E2E_DOCTOR_EMAIL"),
    password: requiredEnv("E2E_DOCTOR_PASSWORD"),
    role: "doctor",
    dashboard: "/doctor",
  },

  admin: {
    email: requiredEnv("E2E_ADMIN_EMAIL"),
    password: requiredEnv("E2E_ADMIN_PASSWORD"),
    role: "admin",
    dashboard: "/admin",
  },
} as const;

export type TestRole = keyof typeof users;
