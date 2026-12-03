
import api from "@/lib/api";

import type {
  User,
  LoginRequest,
  RegisterRequest,
  TokenResponse,
} from "@/types/auth";

export const authService = {
  async login(data: LoginRequest): Promise<TokenResponse> {
    const response = await api.post<TokenResponse>(
      "/auth/login",
      data
    );

    return response.data;
  },

  async register(data: RegisterRequest): Promise<User> {
    const response = await api.post<User>(
      "/auth/register",
      data
    );

    return response.data;
  },

  async getCurrentUser(token: string): Promise<User> {
    const response = await api.get<User>("/auth/me", {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    return response.data;
  },
};