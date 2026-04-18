import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await login(email, password);
      navigate("/");
    } catch {
      setError("Invalid email or password.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center px-4" style={{ background: "#FFFFFF" }}>
      <div className="w-full max-w-md">
        {/* Logo */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-black uppercase tracking-tighter">
            <span style={{ color: "#F5C400", WebkitTextStroke: "1px #000" }}>Up</span>
            <span style={{ color: "#000" }}>stride</span>
          </h1>
          <p className="text-xs font-black uppercase tracking-widest mt-1" style={{ color: "#aaa" }}>
            AI Resume &amp; Profile Tools
          </p>
        </div>

        {/* Card */}
        <div className="p-8" style={{ background: "#fff", border: "3px solid #000", boxShadow: "6px 6px 0 #F5C400" }}>
          <h2 className="text-2xl font-black uppercase mb-6" style={{ color: "#000" }}>Sign In</h2>

          {error && (
            <div className="mb-4 p-3 text-sm font-bold uppercase" style={{ background: "#FFF0F0", border: "2px solid #dc2626", color: "#dc2626" }}>
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="flex flex-col gap-4">
            <div>
              <label className="block text-xs font-black uppercase mb-1" style={{ color: "#000" }}>Email</label>
              <input
                type="email" value={email} onChange={(e) => setEmail(e.target.value)} required
                className="w-full px-4 py-3 text-sm font-medium outline-none"
                style={{ background: "#FAFAFA", border: "2px solid #000", color: "#000" }}
                onFocus={(e) => (e.currentTarget.style.borderColor = "#F5C400")}
                onBlur={(e) => (e.currentTarget.style.borderColor = "#000")}
                placeholder="you@example.com"
              />
            </div>
            <div>
              <label className="block text-xs font-black uppercase mb-1" style={{ color: "#000" }}>Password</label>
              <input
                type="password" value={password} onChange={(e) => setPassword(e.target.value)} required
                className="w-full px-4 py-3 text-sm font-medium outline-none"
                style={{ background: "#FAFAFA", border: "2px solid #000", color: "#000" }}
                onFocus={(e) => (e.currentTarget.style.borderColor = "#F5C400")}
                onBlur={(e) => (e.currentTarget.style.borderColor = "#000")}
                placeholder="••••••••"
              />
            </div>
            <button
              type="submit" disabled={loading}
              className="w-full py-3 font-black uppercase text-sm tracking-widest"
              style={{ background: "#F5C400", color: "#000", border: "3px solid #000", boxShadow: "4px 4px 0 #000", cursor: loading ? "not-allowed" : "pointer", opacity: loading ? 0.7 : 1 }}
            >
              {loading ? "Signing in..." : "Sign In →"}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
