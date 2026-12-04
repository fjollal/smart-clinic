
import { randomUUID } from "node:crypto";

export function generatePatient() {
  return {
    firstName: "Automation",
    lastName: "Patient",
    email: `e2e.${randomUUID()}@example.com`,
    password: "SmartClinic123!",
  };
}
