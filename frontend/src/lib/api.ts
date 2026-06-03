import axios from "axios";
import { signOut, getCurrentUser } from "@/lib/supabase";

const api = axios.create({
  baseURL: "/api",
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use(async (config) => {
  const user = await getCurrentUser();
  if (user) {
    config.headers.Authorization = `Bearer ${localStorage.getItem("sb-access-token")}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      await signOut();
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);

export default api;
