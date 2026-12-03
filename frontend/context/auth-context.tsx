
"use client";

import {
  createContext,
  useState,
  useEffect,
  type ReactNode,
} from "react";

import axios from "axios";

import { authService } from "@/services/auth_service";

import {
  getAccessToken,
  setAccessToken,
  removeAccessToken,
} from "@/lib/auth";

import type {
  User,
  LoginRequest,
  RegisterRequest,
  AuthContextType,
} from "@/types/auth";

export const AuthContext = createContext<
  AuthContextType | undefined
>(undefined);

export function AuthProvider({
  children,
}: {
  children: ReactNode;
}) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    async function initializeAuth() {
      const token = getAccessToken();

      if (!token) {
        setIsLoading(false);
        return;
      }

      try {
        const currentUser =
          await authService.getCurrentUser(token);

        setUser(currentUser);
      } catch (error) {
        if (
          axios.isAxiosError(error) &&
          [401, 403].includes(error.response?.status ?? 0)
        ) {
          removeAccessToken();
        }

        setUser(null);
      } finally {
        setIsLoading(false);
      }
    }

    initializeAuth();
  }, []);

  async function login(data: LoginRequest): Promise<User> {
    const response = await authService.login(data);

    const token = response.access_token;

    setAccessToken(token);

    try {
      const currentUser =
        await authService.getCurrentUser(token);

      setUser(currentUser);

      return currentUser;
    } catch (error) {
      removeAccessToken();
      setUser(null);
      throw error;
    }
  }

  async function register(
    data: RegisterRequest
  ): Promise<User> {
    return authService.register(data);
  }

  function logout() {
    removeAccessToken();
    setUser(null);
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        isLoading,
        isAuthenticated: Boolean(user),
        login,
        register,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}
