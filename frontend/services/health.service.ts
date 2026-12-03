
import api from "@/lib/api";

import type {
  HealthResponse,
  DatabaseHealthResponse,
} from "@/types";

export async function getHealth(): Promise<HealthResponse> {
  const response = await api.get<HealthResponse>("/health");

  return response.data;
}

export async function getDatabaseHealth(): Promise<DatabaseHealthResponse> {
  const response =
    await api.get<DatabaseHealthResponse>("/health/db");

  return response.data;
}
