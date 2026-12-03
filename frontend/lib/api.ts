
import axios from "axios";

import {
  getAccessToken,
  removeAccessToken,
} from "@/lib/auth";

const api = axios.create({
  baseURL: "/backend",
  timeout: 10000,
  headers: {
    "Content-Type": "application/json",
  },
});

api.interceptors.request.use(
  (config) => {
    const token = getAccessToken();

    if (token && !config.headers.Authorization) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  },
  (error) => Promise.reject(error)
);

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (
      typeof window !== "undefined" &&
      error.response?.status === 401 &&
      !error.config?.url?.startsWith("/auth/login") &&
      getAccessToken()
    ) {
      removeAccessToken();
      window.location.replace("/login");
    }

    return Promise.reject(error);
  }
);

export default api;