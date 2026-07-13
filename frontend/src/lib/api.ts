import axios from "axios";

const ACCESS = "access_token";
const REFRESH = "refresh_token";

export const tokens = {
  get access() {
    return localStorage.getItem(ACCESS);
  },
  get refresh() {
    return localStorage.getItem(REFRESH);
  },
  set(access: string, refresh: string) {
    localStorage.setItem(ACCESS, access);
    localStorage.setItem(REFRESH, refresh);
  },
  clear() {
    localStorage.removeItem(ACCESS);
    localStorage.removeItem(REFRESH);
  },
};

export const api = axios.create({ baseURL: "/api" });

api.interceptors.request.use((config) => {
  const t = tokens.access;
  if (t) config.headers.Authorization = `Bearer ${t}`;
  return config;
});

let refreshing: Promise<string> | null = null;

api.interceptors.response.use(
  (r) => r,
  async (error) => {
    const original = error.config as any;
    if (error.response?.status === 401 && tokens.refresh && !original._retry) {
      original._retry = true;
      try {
        refreshing =
          refreshing ??
          api
            .post("/auth/refresh/", { refresh: tokens.refresh })
            .then((res) => {
              const access = res.data.access as string;
              tokens.set(access, tokens.refresh as string);
              return access;
            });
        const access = await refreshing;
        refreshing = null;
        original.headers.Authorization = `Bearer ${access}`;
        return api(original);
      } catch {
        refreshing = null;
        tokens.clear();
        window.location.href = "/login";
      }
    }
    return Promise.reject(error);
  },
);
