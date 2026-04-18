import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const features = [
  { icon: "🤖", title: "AI-Powered Enhancement", description: "GPT rewrites your bullet points with strong action verbs and quantified results." },
  { icon: "🎯", title: "ATS Keyword Matching", description: "Compare your resume against any job description and get an ATS compatibility score." },
  { icon: "📄", title: "Multiple Formats", description: "Upload PDF or DOCX, download your enhanced resume in either format." },
  { icon: "⚡", title: "Instant Results", description: "Get your polished resume in seconds — side-by-side comparison included." },
];

const steps = [
  { num: "01", title: "Upload", description: "Drop your resume (PDF or DOCX)" },
  { num: "02", title: "Choose", description: "Select enhancement options" },
  { num: "03", title: "Enhance", description: "AI polishes your resume" },
  { num: "04", title: "Download", description: "Get your improved resume" },
];

const S = {
  page: { background: "#FFFFFF" } as React.CSSProperties,
  tag: { background: "#F5C400", color: "#000", border: "2px solid #000", padding: "6px 16px", fontSize: 11, fontWeight: 800, textTransform: "uppercase" as const, letterSpacing: "0.15em", display: "inline-block", marginBottom: 20 },
  h1: { fontSize: "clamp(36px,6vw,72px)", fontWeight: 900, lineHeight: 1, textTransform: "uppercase" as const, letterSpacing: "-0.03em", marginBottom: 16, color: "#000" },
  section: { maxWidth: 960, margin: "0 auto", padding: "48px 24px" },
  sectionTitle: { fontSize: 24, fontWeight: 900, textTransform: "uppercase" as const, borderBottom: "3px solid #000", paddingBottom: 10, marginBottom: 24, color: "#000" },
};

export default function HomePage() {
  const { user } = useAuth();

  return (
    <div style={S.page}>
      {/* Hero */}
      <section style={{ ...S.section, paddingTop: 64, paddingBottom: 48, textAlign: "center" }}>
        <div className="animate-fade-in-up">
          <div style={S.tag}>AI Resume &amp; Profile Tools</div>
          <h1 style={S.h1}>
            Polish Your Resume.
            <br />
            <span style={{ color: "#F5C400", WebkitTextStroke: "2px #000" }}>Land Your Dream Job.</span>
          </h1>
          <p style={{ fontSize: 16, color: "#555", maxWidth: 560, margin: "0 auto 32px", lineHeight: 1.7, fontWeight: 500 }}>
            Upload your resume and let AI transform it into a job-winning document. Optimized for ATS systems and tailored to your target role.
          </p>
          <Link
            to="/upload"
            className="inline-flex items-center gap-2 animate-pulse-glow"
            style={{ background: "#F5C400", color: "#000", border: "3px solid #000", boxShadow: "5px 5px 0 #000", padding: "14px 32px", fontWeight: 900, fontSize: 14, textTransform: "uppercase", letterSpacing: "0.1em" }}
          >
            Enhance My Resume →
          </Link>
        </div>
      </section>

      {/* LinkedIn Review — top feature */}
      <section style={{ maxWidth: 960, margin: "0 auto", padding: "0 24px 40px" }}>
        <div style={{ padding: "28px 32px", background: "#EBF5FB", border: "3px solid #0077b5", boxShadow: "5px 5px 0 #0077b5", display: "flex", flexDirection: "row", alignItems: "center", gap: 24, flexWrap: "wrap" as const }}>
          <div style={{ fontSize: 48, flexShrink: 0 }}>💼</div>
          <div style={{ flex: 1 }}>
            <div style={{ display: "inline-block", background: "#0077b5", color: "#fff", padding: "3px 10px", fontSize: 10, fontWeight: 800, textTransform: "uppercase" as const, letterSpacing: "0.1em", marginBottom: 8 }}>LinkedIn Review</div>
            <h2 style={{ fontSize: 22, fontWeight: 900, textTransform: "uppercase" as const, color: "#000", marginBottom: 6 }}>AI Profile Coach</h2>
            <p style={{ fontSize: 13, color: "#555", maxWidth: 400, lineHeight: 1.6 }}>
              Upload your LinkedIn PDF — scored review, section-by-section analysis, and rewrites for every weak spot in seconds.
            </p>
          </div>
          <Link
            to="/linkedin-review"
            style={{ background: "#0077b5", color: "#fff", border: "3px solid #005582", boxShadow: "4px 4px 0 #005582", padding: "12px 24px", fontWeight: 900, fontSize: 13, textTransform: "uppercase" as const, flexShrink: 0, whiteSpace: "nowrap" as const }}
          >
            Review My LinkedIn →
          </Link>
        </div>
      </section>

      {/* Features */}
      <section style={S.section}>
        <h2 style={S.sectionTitle}>Everything You Need</h2>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill,minmax(220px,1fr))", gap: 16 }}>
          {features.map((f) => (
            <div
              key={f.title}
              style={{ padding: 24, background: "#fff", border: "2px solid #000", boxShadow: "4px 4px 0 #F5C400", transition: "box-shadow 0.15s" }}
              onMouseEnter={(e) => (e.currentTarget.style.boxShadow = "6px 6px 0 #000")}
              onMouseLeave={(e) => (e.currentTarget.style.boxShadow = "4px 4px 0 #F5C400")}
            >
              <span style={{ fontSize: 28, display: "block", marginBottom: 12 }}>{f.icon}</span>
              <h3 style={{ fontSize: 13, fontWeight: 900, textTransform: "uppercase" as const, color: "#000", marginBottom: 8 }}>{f.title}</h3>
              <p style={{ fontSize: 13, color: "#666", lineHeight: 1.6 }}>{f.description}</p>
            </div>
          ))}
        </div>
      </section>

      {/* How It Works */}
      <section style={{ ...S.section, background: "#FFFBEA", borderTop: "3px solid #000", borderBottom: "3px solid #000" }}>
        <h2 style={S.sectionTitle}>How It Works</h2>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill,minmax(180px,1fr))", gap: 16 }}>
          {steps.map((s, i) => (
            <div key={s.num} style={{ padding: 20, background: "#fff", border: "2px solid #000", position: "relative" }}>
              <div style={{ fontSize: 48, fontWeight: 900, color: "#F5C400", lineHeight: 1, marginBottom: 8, WebkitTextStroke: "1px #000" }}>{s.num}</div>
              <h3 style={{ fontWeight: 900, textTransform: "uppercase" as const, fontSize: 13, color: "#000", marginBottom: 4 }}>{s.title}</h3>
              <p style={{ fontSize: 12, color: "#666" }}>{s.description}</p>
              {i < steps.length - 1 && (
                <span style={{ position: "absolute", right: -14, top: "50%", transform: "translateY(-50%)", fontSize: 18, fontWeight: 900, color: "#000", zIndex: 1 }}>→</span>
              )}
            </div>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section style={{ maxWidth: 680, margin: "0 auto", padding: "48px 24px", textAlign: "center" }}>
        <div style={{ padding: "48px 32px", background: "#fff", border: "3px solid #000", boxShadow: "8px 8px 0 #F5C400" }}>
          <h2 style={{ fontSize: 28, fontWeight: 900, textTransform: "uppercase" as const, color: "#000", marginBottom: 12 }}>Ready to Stand Out?</h2>
          <p style={{ color: "#666", marginBottom: 28, fontSize: 14 }}>
            Welcome back, <strong style={{ color: "#000" }}>{user?.email.split("@")[0]}</strong>. Your AI tools are ready.
          </p>
          <Link
            to="/upload"
            style={{ background: "#F5C400", color: "#000", border: "3px solid #000", boxShadow: "4px 4px 0 #000", padding: "14px 32px", fontWeight: 900, fontSize: 13, textTransform: "uppercase" as const, display: "inline-block" }}
          >
            Get Started — It's Free →
          </Link>
        </div>
      </section>
    </div>
  );
}
