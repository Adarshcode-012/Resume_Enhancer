import { Link, useNavigate, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Header() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  function handleLogout() {
    logout();
    navigate("/login");
  }

  const navLink = (to: string, label: string) => (
    <Link
      to={to}
      className="px-3 py-2 text-xs font-black uppercase tracking-wider"
      style={{
        color: location.pathname === to ? "#000" : "#888",
        background: location.pathname === to ? "#F5C400" : "transparent",
        border: location.pathname === to ? "2px solid #000" : "2px solid transparent",
        transition: "all 0.1s",
      }}
      onMouseEnter={(e) => {
        if (location.pathname !== to) e.currentTarget.style.color = "#000";
      }}
      onMouseLeave={(e) => {
        if (location.pathname !== to) e.currentTarget.style.color = "#888";
      }}
    >
      {label}
    </Link>
  );

  return (
    <header
      className="sticky top-0 z-50"
      style={{ background: "#FFFFFF", borderBottom: "3px solid #000" }}
    >
      <div className="max-w-6xl mx-auto px-6 py-3 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-0.5">
          <span className="text-xl font-black uppercase tracking-tighter" style={{ color: "#F5C400", WebkitTextStroke: "1px #000" }}>
            Up
          </span>
          <span className="text-xl font-black uppercase tracking-tighter" style={{ color: "#000" }}>
            stride
          </span>
        </Link>

        <nav className="flex items-center gap-1 flex-wrap">
          {navLink("/founder-intern", "Founder's Office Intern")}

          {user && (
            <>
              {navLink("/leaderboard", "Leaderboard")}
              {navLink("/upload", "Resume")}
              {navLink("/linkedin-review", "LinkedIn")}
              {user.is_admin && navLink("/admin", "Admin")}

              <div className="flex items-center gap-2 ml-2 pl-2" style={{ borderLeft: "2px solid #ddd" }}>
                <span className="text-xs font-bold" style={{ color: "#aaa" }}>
                  {user.email.split("@")[0]}
                </span>
                <button
                  onClick={handleLogout}
                  className="px-3 py-2 text-xs font-black uppercase tracking-wider"
                  style={{ background: "transparent", border: "2px solid #000", color: "#000", cursor: "pointer" }}
                  onMouseEnter={(e) => { e.currentTarget.style.background = "#000"; e.currentTarget.style.color = "#F5C400"; }}
                  onMouseLeave={(e) => { e.currentTarget.style.background = "transparent"; e.currentTarget.style.color = "#000"; }}
                >
                  Logout
                </button>
              </div>
            </>
          )}

          {!user && (
            <Link
              to="/login"
              className="px-5 py-2 text-xs font-black uppercase tracking-wider ml-2"
              style={{ background: "#F5C400", color: "#000", border: "2px solid #000", boxShadow: "3px 3px 0 #000" }}
            >
              Sign In →
            </Link>
          )}
        </nav>
      </div>
    </header>
  );
}
