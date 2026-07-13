import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { api, tokens } from "./api";

interface AuthState {
  authed: boolean;
  mfaEnabled: boolean;
  login: (username: string, password: string, otp?: string) => Promise<void>;
  logout: () => void;
  refreshMfa: () => Promise<void>;
}

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [authed, setAuthed] = useState(!!tokens.access);
  const [mfaEnabled, setMfaEnabled] = useState(false);

  async function refreshMfa() {
    if (!tokens.access) return;
    try {
      const { data } = await api.get("/auth/mfa/status/");
      setMfaEnabled(data.mfa_enabled);
    } catch {
      /* ignore */
    }
  }

  useEffect(() => {
    if (authed) refreshMfa();
  }, [authed]);

  async function login(username: string, password: string, otp?: string) {
    const { data } = await api.post("/auth/login/", {
      username,
      password,
      otp_token: otp ?? "",
    });
    tokens.set(data.access, data.refresh);
    setAuthed(true);
    setMfaEnabled(data.mfa_enabled);
  }

  function logout() {
    tokens.clear();
    setAuthed(false);
  }

  return (
    <AuthContext.Provider value={{ authed, mfaEnabled, login, logout, refreshMfa }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth outside provider");
  return ctx;
}
