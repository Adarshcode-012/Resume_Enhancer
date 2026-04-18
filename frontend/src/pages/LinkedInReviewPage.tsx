import { useState, useRef, useCallback } from "react";

const API_URL = import.meta.env.DEV ? "" : (import.meta.env.VITE_API_URL || "");

// ─── Types ────────────────────────────────────────────────────────────────────

interface SectionDetail {
  current:  string;
  analysis: string;
  issues:   string[];
  improved: string;
  tips:     string[];
}

interface ReviewResult {
  name:             string;
  overall_score:    number;
  grade:            string;
  summary_verdict:  string;
  scores: {
    headline:       { score: number; weight: number };
    summary:        { score: number; weight: number };
    experience:     { score: number; weight: number };
    skills:         { score: number; weight: number };
    projects:       { score: number; weight: number };
    certifications: { score: number; weight: number };
  };
  sections: {
    headline:       SectionDetail;
    summary:        SectionDetail;
    experience:     SectionDetail;
    skills:         SectionDetail;
    projects:       SectionDetail;
    certifications: SectionDetail;
  };
  top_priorities:        string[];
  strengths:             string[];
  profile_completeness:  Record<string, boolean>;
  keyword_gaps:          string[];
  token_usage:           { input_tokens: number; output_tokens: number; cost_usd: number };
}

// ─── Helpers ─────────────────────────────────────────────────────────────────

const GRADE_COLOR: Record<string, string> = {
  A: "#10b981", B: "#3b82f6", C: "#f59e0b", D: "#ef4444",
};

const SECTION_LABELS: Record<string, string> = {
  headline: "Headline", summary: "Summary / About",
  experience: "Experience", skills: "Skills",
  projects: "Projects", certifications: "Certifications",
};

const SECTION_ICONS: Record<string, string> = {
  headline: "✦", summary: "📝", experience: "💼",
  skills: "🛠️", projects: "🚀", certifications: "🎖️",
};

function scoreColor(s: number) {
  if (s >= 80) return "#10b981";
  if (s >= 60) return "#3b82f6";
  if (s >= 40) return "#f59e0b";
  return "#ef4444";
}

function ScoreRing({ score, size = 80 }: { score: number; size?: number }) {
  const r = (size - 10) / 2;
  const circ = 2 * Math.PI * r;
  const dash = (score / 100) * circ;
  return (
    <svg width={size} height={size} style={{ transform: "rotate(-90deg)" }}>
      <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="#1e293b" strokeWidth="7" />
      <circle
        cx={size / 2} cy={size / 2} r={r} fill="none"
        stroke={scoreColor(score)} strokeWidth="7"
        strokeDasharray={`${dash} ${circ}`}
        strokeLinecap="round"
        style={{ transition: "stroke-dasharray 1s ease" }}
      />
    </svg>
  );
}

// ─── Report HTML generator ────────────────────────────────────────────────────

function buildReportHTML(r: ReviewResult): string {
  const sectionKeys = ["headline", "summary", "experience", "skills", "projects", "certifications"] as const;

  const sectionCards = sectionKeys.map(key => {
    const sec = r.sections[key];
    const sc  = r.scores[key];
    if (!sec) return "";
    return `
    <div class="section-card">
      <div class="section-header">
        <div class="section-title">
          <span class="icon">${SECTION_ICONS[key]}</span>
          <h3>${SECTION_LABELS[key]}</h3>
        </div>
        <div class="score-pill" style="background:${scoreColor(sc.score)}22;color:${scoreColor(sc.score)};border:1px solid ${scoreColor(sc.score)}44">
          ${sc.score}/100
        </div>
      </div>
      <div class="score-bar-wrap"><div class="score-bar" style="width:${sc.score}%;background:${scoreColor(sc.score)}"></div></div>

      <div class="analysis-text">${sec.analysis}</div>

      ${sec.issues.length ? `
      <div class="issues-list">
        <p class="label-sm">Issues Found</p>
        <ul>${sec.issues.map(i => `<li>${i}</li>`).join("")}</ul>
      </div>` : ""}

      <div class="compare-grid">
        <div class="compare-box current">
          <p class="label-sm">Current</p>
          <p>${sec.current}</p>
        </div>
        <div class="compare-box improved">
          <p class="label-sm">Suggested</p>
          <p>${sec.improved}</p>
        </div>
      </div>

      ${sec.tips.length ? `
      <div class="tips-list">
        <p class="label-sm">Quick Tips</p>
        ${sec.tips.map(t => `<div class="tip">→ ${t}</div>`).join("")}
      </div>` : ""}
    </div>`;
  }).join("\n");

  const completenessItems = Object.entries(r.profile_completeness)
    .map(([k, v]) => `<div class="complete-item ${v ? "done" : "miss"}">
      <span>${v ? "✓" : "✗"}</span>
      <span>${k.replace(/_/g, " ")}</span>
    </div>`).join("");

  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${r.name} — LinkedIn Review</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
<style>
  *{margin:0;padding:0;box-sizing:border-box}
  body{font-family:'Inter',sans-serif;background:#f8fafc;color:#0f172a;line-height:1.6}
  .page{max-width:900px;margin:0 auto;padding:40px 24px}
  /* Header */
  .report-header{background:linear-gradient(135deg,#1e3a5f,#0f172a);color:white;padding:40px;border-radius:20px;margin-bottom:32px;display:flex;align-items:center;justify-content:space-between;gap:24px}
  .header-left h1{font-size:1.8rem;font-weight:800;margin-bottom:4px}
  .header-left .sub{opacity:.7;font-size:.9rem}
  .verdict{font-size:.95rem;opacity:.85;margin-top:12px;max-width:500px;line-height:1.6}
  .grade-circle{width:90px;height:90px;border-radius:50%;display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:800;flex-shrink:0;border:3px solid rgba(255,255,255,.2)}
  .grade-circle .g{font-size:2.2rem}
  .grade-circle .s{font-size:.85rem;opacity:.8}
  /* Score grid */
  .score-overview{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-bottom:32px}
  .score-card{background:white;border:1px solid #e2e8f0;border-radius:16px;padding:20px;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,.04)}
  .score-card .sc-num{font-size:1.8rem;font-weight:800;margin-bottom:2px}
  .score-card .sc-label{font-size:.8rem;color:#64748b;text-transform:uppercase;letter-spacing:.05em}
  /* Priority + Strengths */
  .two-col{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:32px}
  .info-card{background:white;border:1px solid #e2e8f0;border-radius:16px;padding:24px;box-shadow:0 2px 8px rgba(0,0,0,.04)}
  .info-card h3{font-size:1rem;font-weight:700;margin-bottom:14px;display:flex;align-items:center;gap:8px}
  .priority-item{display:flex;gap:10px;align-items:flex-start;margin-bottom:10px;font-size:.9rem;color:#374151}
  .priority-num{background:#3b82f6;color:white;width:22px;height:22px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:.75rem;font-weight:700;flex-shrink:0;margin-top:1px}
  .strength-item{display:flex;align-items:flex-start;gap:8px;margin-bottom:8px;font-size:.9rem;color:#374151}
  .strength-item::before{content:"✓";color:#10b981;font-weight:700;flex-shrink:0}
  /* Section cards */
  .section-card{background:white;border:1px solid #e2e8f0;border-radius:16px;padding:28px;margin-bottom:20px;box-shadow:0 2px 8px rgba(0,0,0,.04)}
  .section-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}
  .section-title{display:flex;align-items:center;gap:10px}
  .section-title .icon{font-size:1.2rem}
  .section-title h3{font-size:1.1rem;font-weight:700}
  .score-pill{padding:4px 12px;border-radius:100px;font-size:.85rem;font-weight:700}
  .score-bar-wrap{height:5px;background:#f1f5f9;border-radius:10px;margin-bottom:16px}
  .score-bar{height:100%;border-radius:10px;transition:width 1s ease}
  .analysis-text{font-size:.9rem;color:#475569;margin-bottom:16px;line-height:1.7}
  .label-sm{font-size:.75rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:#94a3b8;margin-bottom:8px}
  .issues-list{background:#fff7ed;border:1px solid #fed7aa;border-radius:10px;padding:14px;margin-bottom:16px}
  .issues-list ul{padding-left:16px}
  .issues-list li{font-size:.88rem;color:#92400e;margin-bottom:4px;line-height:1.5}
  .compare-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px}
  .compare-box{border-radius:10px;padding:14px}
  .compare-box.current{background:#f1f5f9;border:1px solid #e2e8f0}
  .compare-box.improved{background:#ecfdf5;border:1px solid #a7f3d0}
  .compare-box p:last-child{font-size:.88rem;color:#374151;line-height:1.6}
  .compare-box.improved p:last-child{color:#065f46;font-weight:500}
  .tips-list{background:#eff6ff;border:1px solid #bfdbfe;border-radius:10px;padding:14px}
  .tip{font-size:.88rem;color:#1e40af;margin-bottom:5px;line-height:1.5}
  /* Completeness */
  .completeness-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:32px}
  .complete-item{background:white;border:1px solid #e2e8f0;border-radius:10px;padding:12px 14px;display:flex;align-items:center;gap:8px;font-size:.85rem;font-weight:500}
  .complete-item.done{color:#065f46}
  .complete-item.done span:first-child{color:#10b981;font-weight:700}
  .complete-item.miss{color:#991b1b}
  .complete-item.miss span:first-child{color:#ef4444;font-weight:700}
  /* Keyword gaps */
  .keyword-gap{display:inline-block;padding:5px 12px;border-radius:100px;background:#fef3c7;border:1px solid #fcd34d;color:#92400e;font-size:.82rem;font-weight:500;margin:4px}
  /* Footer */
  .report-footer{text-align:center;margin-top:40px;padding:20px;color:#94a3b8;font-size:.8rem;border-top:1px solid #e2e8f0}
  /* Print */
  .print-btn{position:fixed;bottom:28px;right:28px;background:linear-gradient(135deg,#3b82f6,#1d4ed8);color:white;border:none;padding:14px 24px;border-radius:12px;font-size:.9rem;font-weight:700;cursor:pointer;box-shadow:0 8px 24px rgba(59,130,246,.4);z-index:100}
  .print-btn:hover{transform:translateY(-2px)}
  @media print{
    .print-btn{display:none}
    body{background:white}
    .section-card,.info-card,.score-card{break-inside:avoid;box-shadow:none}
    .report-header{background:linear-gradient(135deg,#1e3a5f,#0f172a)!important;-webkit-print-color-adjust:exact;print-color-adjust:exact}
  }
  @media(max-width:640px){
    .score-overview,.two-col,.compare-grid,.completeness-grid{grid-template-columns:1fr}
    .report-header{flex-direction:column;text-align:center}
  }
</style>
</head>
<body>
<button class="print-btn" onclick="window.print()">⬇ Download PDF</button>
<div class="page">

  <!-- Header -->
  <div class="report-header">
    <div class="header-left">
      <div class="sub">LinkedIn Profile Review</div>
      <h1>${r.name || "Your Profile"}</h1>
      <p class="verdict">${r.summary_verdict}</p>
    </div>
    <div class="grade-circle" style="background:${GRADE_COLOR[r.grade] || "#3b82f6"}33;border-color:${GRADE_COLOR[r.grade] || "#3b82f6"}66">
      <span class="g" style="color:${GRADE_COLOR[r.grade] || "#3b82f6"}">${r.grade}</span>
      <span class="s">${r.overall_score}/100</span>
    </div>
  </div>

  <!-- Score overview -->
  <div class="score-overview">
    ${Object.entries(r.scores).map(([key, val]) => `
    <div class="score-card">
      <div class="sc-num" style="color:${scoreColor(val.score)}">${val.score}</div>
      <div class="sc-label">${SECTION_LABELS[key] || key}</div>
    </div>`).join("")}
  </div>

  <!-- Priorities + Strengths -->
  <div class="two-col">
    <div class="info-card">
      <h3>🎯 Top 3 Priorities</h3>
      ${r.top_priorities.map((p, i) => `
      <div class="priority-item">
        <span class="priority-num">${i + 1}</span>
        <span>${p}</span>
      </div>`).join("")}
    </div>
    <div class="info-card">
      <h3>✅ Strengths</h3>
      ${r.strengths.map(s => `<div class="strength-item">${s}</div>`).join("")}
    </div>
  </div>

  <!-- Profile Completeness -->
  <div class="info-card" style="margin-bottom:20px">
    <h3 style="margin-bottom:16px">📋 Profile Completeness</h3>
    <div class="completeness-grid" style="margin-bottom:0">
      ${completenessItems}
    </div>
  </div>

  <!-- Keyword Gaps -->
  ${r.keyword_gaps?.length ? `
  <div class="info-card" style="margin-bottom:32px">
    <h3 style="margin-bottom:12px">🔍 Missing Keywords</h3>
    <div>${r.keyword_gaps.map(k => `<span class="keyword-gap">${k}</span>`).join("")}</div>
  </div>` : ""}

  <!-- Section details -->
  <h2 style="font-size:1.2rem;font-weight:800;margin-bottom:20px">Section-by-Section Analysis</h2>
  ${sectionCards}

  <div class="report-footer">
    Generated by <strong>Upstride AI Resume Builder</strong> · LinkedIn Review Engine ·
    Cost: $${r.token_usage?.cost_usd?.toFixed(5) || "0.00000"}
  </div>
</div>
</body>
</html>`;
}

// ─── Main Page ────────────────────────────────────────────────────────────────

export default function LinkedInReviewPage() {
  const [file, setFile]           = useState<File | null>(null);
  const [dragging, setDragging]   = useState(false);
  const [loading, setLoading]     = useState(false);
  const [result, setResult]       = useState<ReviewResult | null>(null);
  const [error, setError]         = useState<string>("");
  const [openSection, setOpenSection] = useState<string | null>("headline");
  const fileInputRef = useRef<HTMLInputElement>(null);

  const sectionKeys = ["headline", "summary", "experience", "skills", "projects", "certifications"] as const;

  // ── Upload handling ────────────────────────────────────────────────────────
  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault(); setDragging(false);
    const f = e.dataTransfer.files[0];
    if (f?.type === "application/pdf") setFile(f);
    else setError("Please upload a PDF file.");
  }, []);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    if (f) setFile(f);
  };

  const handleSubmit = async () => {
    if (!file) return;
    setLoading(true); setError(""); setResult(null);
    const form = new FormData();
    form.append("file", file);
    const token = localStorage.getItem("upstride_token");
    try {
      const res = await fetch(`${API_URL}/api/linkedin/review`, {
        method: "POST",
        body: form,
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (!res.ok) {
        const e = await res.json().catch(() => ({ detail: res.statusText }));
        throw new Error(e.detail || res.statusText);
      }
      const data: ReviewResult = await res.json();
      setResult(data);
    } catch (err: any) {
      setError(err.message || "Review failed. Try again.");
    } finally {
      setLoading(false);
    }
  };

  const downloadReport = () => {
    if (!result) return;
    const html  = buildReportHTML(result);
    const blob  = new Blob([html], { type: "text/html" });
    const url   = URL.createObjectURL(blob);
    const a     = document.createElement("a");
    a.href      = url;
    a.download  = `${(result.name || "linkedin").replace(/\s+/g, "_")}_review.html`;
    a.click();
    URL.revokeObjectURL(url);
  };

  // ── Render ─────────────────────────────────────────────────────────────────
  return (
    <div className="max-w-4xl mx-auto px-6 py-12">

      {/* Page header */}
      <div className="text-center mb-10 animate-fade-in-up">
        <span className="inline-block px-4 py-1.5 rounded-full text-xs font-medium bg-accent/10 text-accent border border-accent/20 mb-4">
          LinkedIn Review
        </span>
        <h1 className="text-3xl sm:text-4xl font-bold mb-3">
          Get Your LinkedIn Profile Reviewed
        </h1>
        <p className="text-text-secondary max-w-xl mx-auto text-sm">
          Upload your LinkedIn profile PDF — AI scores every section, flags weak spots,
          and shows you exactly what to rewrite.
        </p>
      </div>

      {/* Upload card */}
      {!result && (
        <div className="rounded-2xl border border-border bg-card p-8 mb-6 animate-fade-in-up">
          <h2 className="font-semibold text-base mb-5 flex items-center gap-2">
            <span className="text-xl">📄</span> Upload LinkedIn PDF
            <span className="text-xs text-text-secondary font-normal ml-1">
              (Save your LinkedIn profile as PDF)
            </span>
          </h2>

          {/* Drop zone */}
          <div
            onDragOver={e => { e.preventDefault(); setDragging(true); }}
            onDragLeave={() => setDragging(false)}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
            className={`border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-all duration-200 ${
              dragging ? "border-accent bg-accent/5" : "border-border hover:border-accent/50 hover:bg-accent/5"
            }`}
          >
            <input ref={fileInputRef} type="file" accept=".pdf" className="hidden" onChange={handleFileChange} />
            <div className="text-4xl mb-3">
              {file ? "✅" : "📎"}
            </div>
            {file ? (
              <>
                <p className="font-semibold text-accent">{file.name}</p>
                <p className="text-xs text-text-secondary mt-1">{(file.size / 1024).toFixed(0)} KB · Click to change</p>
              </>
            ) : (
              <>
                <p className="font-medium mb-1">Drop your LinkedIn PDF here</p>
                <p className="text-sm text-text-secondary">or click to browse · PDF only · max 10 MB</p>
              </>
            )}
          </div>

          {/* How to export hint */}
          <div className="mt-4 p-3 rounded-lg bg-accent/5 border border-accent/10 text-xs text-text-secondary">
            <strong className="text-accent">How to export:</strong> Open your LinkedIn profile →
            More → Save to PDF
          </div>

          {error && (
            <p className="mt-4 text-sm text-red-400 bg-red-400/10 border border-red-400/20 rounded-lg px-4 py-2">
              {error}
            </p>
          )}

          <button
            onClick={handleSubmit}
            disabled={!file || loading}
            className="mt-6 w-full py-3 rounded-xl gradient-primary text-white font-semibold text-sm hover:opacity-90 transition-opacity disabled:opacity-40 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            {loading ? (
              <>
                <span className="animate-spin inline-block w-4 h-4 border-2 border-white border-t-transparent rounded-full" />
                Analysing profile...
              </>
            ) : (
              "Review My LinkedIn Profile →"
            )}
          </button>
        </div>
      )}

      {/* ── Results ──────────────────────────────────────────────────────────── */}
      {result && (
        <div className="animate-fade-in-up space-y-6">

          {/* Hero score card */}
          <div
            className="rounded-2xl p-8 flex flex-col sm:flex-row items-center justify-between gap-6"
            style={{ background: "linear-gradient(135deg, #1e3a5f, #0f172a)", color: "white" }}
          >
            <div className="flex-1">
              <p className="text-xs opacity-60 uppercase tracking-widest mb-1">LinkedIn Review</p>
              <h2 className="text-2xl font-bold mb-1">{result.name || "Your Profile"}</h2>
              <p className="text-sm opacity-80 max-w-md leading-relaxed">{result.summary_verdict}</p>
            </div>
            <div className="flex items-center gap-5 shrink-0">
              <div className="relative w-20 h-20">
                <ScoreRing score={result.overall_score} size={80} />
                <div className="absolute inset-0 flex flex-col items-center justify-center">
                  <span className="text-lg font-black" style={{ color: scoreColor(result.overall_score) }}>
                    {result.overall_score}
                  </span>
                  <span className="text-[10px] opacity-60">/ 100</span>
                </div>
              </div>
              <div
                className="w-14 h-14 rounded-full flex items-center justify-center text-2xl font-black border-2"
                style={{ color: GRADE_COLOR[result.grade] || "#3b82f6", borderColor: GRADE_COLOR[result.grade] || "#3b82f6" }}
              >
                {result.grade}
              </div>
            </div>
          </div>

          {/* Section scores bar */}
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
            {sectionKeys.map(key => {
              const s = result.scores[key];
              return (
                <div key={key} className="rounded-xl border border-border bg-card p-4">
                  <div className="flex justify-between items-center mb-2">
                    <span className="text-xs font-medium text-text-secondary">
                      {SECTION_ICONS[key]} {SECTION_LABELS[key]}
                    </span>
                    <span className="text-sm font-bold" style={{ color: scoreColor(s.score) }}>
                      {s.score}
                    </span>
                  </div>
                  <div className="h-1.5 rounded-full bg-border">
                    <div
                      className="h-full rounded-full transition-all duration-700"
                      style={{ width: `${s.score}%`, background: scoreColor(s.score) }}
                    />
                  </div>
                </div>
              );
            })}
          </div>

          {/* Priorities + Strengths */}
          <div className="grid sm:grid-cols-2 gap-4">
            <div className="rounded-xl border border-border bg-card p-5">
              <h3 className="font-semibold text-sm mb-4 flex items-center gap-2">🎯 Top 3 Priorities</h3>
              {result.top_priorities.map((p, i) => (
                <div key={i} className="flex gap-3 mb-3 text-sm text-text-secondary">
                  <span className="w-5 h-5 rounded-full bg-accent text-white flex items-center justify-center text-xs font-bold shrink-0 mt-0.5">
                    {i + 1}
                  </span>
                  {p}
                </div>
              ))}
            </div>
            <div className="rounded-xl border border-border bg-card p-5">
              <h3 className="font-semibold text-sm mb-4 flex items-center gap-2">✅ Strengths</h3>
              {result.strengths.map((s, i) => (
                <div key={i} className="flex gap-2 mb-2 text-sm text-text-secondary">
                  <span className="text-emerald-400 font-bold shrink-0">✓</span>{s}
                </div>
              ))}
            </div>
          </div>

          {/* Profile completeness */}
          <div className="rounded-xl border border-border bg-card p-5">
            <h3 className="font-semibold text-sm mb-4">📋 Profile Completeness</h3>
            <div className="flex flex-wrap gap-2">
              {Object.entries(result.profile_completeness).map(([k, v]) => (
                <span
                  key={k}
                  className="px-3 py-1.5 rounded-full text-xs font-medium border"
                  style={{
                    background: v ? "#ecfdf5" : "#fef2f2",
                    color:      v ? "#065f46"  : "#991b1b",
                    borderColor:v ? "#a7f3d0"  : "#fecaca",
                  }}
                >
                  {v ? "✓" : "✗"} {k.replace(/_/g, " ")}
                </span>
              ))}
            </div>
          </div>

          {/* Keyword gaps */}
          {result.keyword_gaps?.length > 0 && (
            <div className="rounded-xl border border-border bg-card p-5">
              <h3 className="font-semibold text-sm mb-3">🔍 Missing Keywords</h3>
              <div className="flex flex-wrap gap-2">
                {result.keyword_gaps.map(k => (
                  <span key={k} className="px-3 py-1 rounded-full text-xs bg-yellow-400/10 text-yellow-400 border border-yellow-400/20">
                    {k}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Section accordion */}
          <h3 className="font-bold text-base">Section-by-Section Analysis</h3>
          {sectionKeys.map(key => {
            const sec = result.sections[key];
            const sc  = result.scores[key];
            if (!sec) return null;
            const isOpen = openSection === key;
            return (
              <div key={key} className="rounded-xl border border-border bg-card overflow-hidden">
                <button
                  onClick={() => setOpenSection(isOpen ? null : key)}
                  className="w-full flex items-center justify-between p-4 hover:bg-accent/5 transition-colors text-left"
                >
                  <div className="flex items-center gap-3">
                    <span className="text-lg">{SECTION_ICONS[key]}</span>
                    <span className="font-semibold text-sm">{SECTION_LABELS[key]}</span>
                    <div className="h-1.5 w-20 rounded-full bg-border hidden sm:block">
                      <div className="h-full rounded-full" style={{ width: `${sc.score}%`, background: scoreColor(sc.score) }} />
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="text-sm font-bold" style={{ color: scoreColor(sc.score) }}>{sc.score}/100</span>
                    <span className="text-text-secondary text-xs">{isOpen ? "▲" : "▼"}</span>
                  </div>
                </button>

                {isOpen && (
                  <div className="px-5 pb-5 border-t border-border space-y-4 pt-4">
                    <p className="text-sm text-text-secondary leading-relaxed">{sec.analysis}</p>

                    {sec.issues.length > 0 && (
                      <div className="rounded-lg bg-orange-400/5 border border-orange-400/20 p-4">
                        <p className="text-xs font-bold text-orange-400 uppercase tracking-wider mb-2">Issues Found</p>
                        <ul className="space-y-1">
                          {sec.issues.map((iss, i) => (
                            <li key={i} className="text-sm text-orange-300/80 flex gap-2">
                              <span className="shrink-0">•</span>{iss}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}

                    <div className="grid sm:grid-cols-2 gap-3">
                      <div className="rounded-lg bg-border/30 p-4">
                        <p className="text-xs font-bold text-text-secondary uppercase tracking-wider mb-2">Current</p>
                        <p className="text-sm text-text-secondary leading-relaxed">{sec.current}</p>
                      </div>
                      <div className="rounded-lg bg-emerald-400/5 border border-emerald-400/20 p-4">
                        <p className="text-xs font-bold text-emerald-400 uppercase tracking-wider mb-2">Suggested</p>
                        <p className="text-sm text-emerald-300/90 leading-relaxed font-medium">{sec.improved}</p>
                      </div>
                    </div>

                    {sec.tips.length > 0 && (
                      <div className="rounded-lg bg-accent/5 border border-accent/10 p-4">
                        <p className="text-xs font-bold text-accent uppercase tracking-wider mb-2">Quick Tips</p>
                        {sec.tips.map((t, i) => (
                          <p key={i} className="text-sm text-accent/80 mb-1">→ {t}</p>
                        ))}
                      </div>
                    )}
                  </div>
                )}
              </div>
            );
          })}

          {/* Actions */}
          <div className="flex flex-wrap gap-3 pt-2">
            <button
              onClick={downloadReport}
              className="flex items-center gap-2 px-6 py-2.5 rounded-xl gradient-primary text-white font-semibold text-sm hover:opacity-90 transition-opacity"
            >
              ⬇ Download PDF Report
            </button>
            <button
              onClick={() => { setResult(null); setFile(null); setError(""); }}
              className="px-6 py-2.5 rounded-xl border border-border text-sm font-medium hover:border-accent/50 transition-colors"
            >
              Review Another Profile
            </button>
          </div>

          {/* Token cost */}
          {result.token_usage && (
            <p className="text-xs text-text-secondary/50 pt-1">
              {result.token_usage.input_tokens.toLocaleString()} input + {result.token_usage.output_tokens.toLocaleString()} output tokens ·
              ${result.token_usage.cost_usd.toFixed(5)} · gpt-4o-mini
            </p>
          )}
        </div>
      )}
    </div>
  );
}
