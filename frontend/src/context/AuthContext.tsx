import { createContext, useContext, useState, useEffect, type ReactNode } from "react";
import axios from "axios";

interface AuthUser {
  email: string;
  is_admin: boolean;
}

interface AuthContextType {
  user: AuthUser | null;
  token: string | null;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  isLoading: boolean;
}

const AuthContext = createContext<AuthContextType | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const stored = localStorage.getItem("upstride_token");
    if (stored) {
      setToken(stored);
      fetchMe(stored).finally(() => setIsLoading(false));
    } else {
      setIsLoading(false);
    }
  }, []);

  async function fetchMe(t: string) {
    try {
      const res = await axios.get("/api/auth/me", {
        headers: { Authorization: `Bearer ${t}` },
      });
      setUser({ email: res.data.email, is_admin: res.data.is_admin });
      setToken(t);
    } catch {
      localStorage.removeItem("upstride_token");
      setToken(null);
      setUser(null);
    }
  }

  async function login(email: string, password: string) {
    const res = await axios.post("/api/auth/login", { email, password });
    const { token: t, email: e, is_admin } = res.data;
    localStorage.setItem("upstride_token", t);
    setToken(t);
    setUser({ email: e, is_admin });
  }

  function logout() {
    localStorage.removeItem("upstride_token");
    setToken(null);
    setUser(null);
  }

  return (
    <AuthContext.Provider value={{ user, token, login, logout, isLoading }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
