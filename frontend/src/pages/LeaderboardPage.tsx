import { useEffect, useState } from "react";
import axios from "axios";
import { useAuth } from "../context/AuthContext";
import { MONTH_PRIZES, MONTH_LABELS, INTERN_WEEKS } from "../data/internWeeks";

interface WeekStat { base: number; brownie: number; manual: number; total: number; tasks_done: boolean[]; manual_note: string; evaluated_at: string; }
interface InternEntry { id: string; email: string; rank: number; total_base: number; total_brownie: number; total_manual: number; total_earned: number; weeks: Record<number, WeekStat>; month_prizes?: Record<number, { rank: number; prize: number }>; }

const RANK_BADGE: Record<number, { bg: string; border: string; label: string }> = {
  1: { bg: "#F5C400", border: "#000", label: "🥇" },
  2: { bg: "#E8E8E8", border: "#000", label: "🥈" },
  3: { bg: "#E8C9A0", border: "#000", label: "🥉" },
};

function authH(token: string | null) { return token ? { Authorization: `Bearer ${token}` } : {}; }

export default function LeaderboardPage() {
  const { token, user } = useAuth();
  const [board, setBoard] = useState<InternEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeMonth, setActiveMonth] = useState<number | "all">("all");
  const [expanded, setExpanded] = useState<string | null>(null);

  useEffect(() => {
    axios.get("/api/leaderboard", { headers: authH(token) }).then((r) => setBoard(r.data)).finally(() => setLoading(false));
  }, [token]);

  const monthWeeks = (m: number) => INTERN_WEEKS.filter((w) => w.month === m).map((w) => w.week);
  const monthTotal = (e: InternEntry, m: number) => monthWeeks(m).reduce((s, w) => s + (e.weeks[w]?.total ?? 0), 0);

  const sorted = activeMonth === "all"
    ? [...board]
    : [...board].sort((a, b) => monthTotal(b, activeMonth) - monthTotal(a, activeMonth));

  return (
    <div style={{ background: "#FFFFFF", minHeight: "100vh", fontFamily: "'Space Grotesk', sans-serif" }}>
      <div style={{ maxWidth: 960, margin: "0 auto", padding: "40px 24px" }}>

        {/* Header */}
        <div style={{ marginBottom: 32 }}>
          <span style={{ background: "#F5C400", color: "#000", border: "2px solid #000", padding: "4px 12px", fontSize: 11, fontWeight: 800, textTransform: "uppercase", letterSpacing: "0.15em" }}>
            Founder's Office Intern Program
          </span>
          <h1 style={{ fontSize: "clamp(28px,5vw,56px)", fontWeight: 900, textTransform: "uppercase", letterSpacing: "-0.03em", marginTop: 12, marginBottom: 4, color: "#000" }}>
            Leaderboard
          </h1>
          <p style={{ color: "#aaa", fontSize: 12, fontWeight: 700, textTransform: "uppercase" }}>Updated weekly · Evaluated by admin</p>
        </div>

        {/* Filter */}
        <div style={{ display: "flex", gap: 8, marginBottom: 24, flexWrap: "wrap" }}>
          {(["all", 1, 2, 3] as const).map((f) => (
            <button key={f} onClick={() => setActiveMonth(f)}
              style={{ padding: "8px 18px", fontWeight: 800, fontSize: 12, textTransform: "uppercase", letterSpacing: "0.08em", background: activeMonth === f ? "#F5C400" : "#fff", color: "#000", border: "2px solid #000", boxShadow: activeMonth === f ? "3px 3px 0 #000" : "none", cursor: "pointer" }}>
              {f === "all" ? "Overall" : `Month ${f}`}
            </button>
          ))}
        </div>

        {loading ? (
          <p style={{ color: "#bbb", fontWeight: 800, textTransform: "uppercase", fontSize: 13 }}>Loading...</p>
        ) : sorted.length === 0 ? (
          <div style={{ padding: "48px 32px", textAlign: "center", border: "2px dashed #ddd" }}>
            <p style={{ fontWeight: 800, fontSize: 14, color: "#bbb" }}>No evaluations yet. Check back after week 1.</p>
          </div>
        ) : (
          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            {sorted.map((entry, idx) => {
              const rank = activeMonth === "all" ? entry.rank : idx + 1;
              const displayTotal = activeMonth === "all" ? entry.total_earned : monthTotal(entry, activeMonth);
              const rb = RANK_BADGE[rank];
              const isMe = entry.email === user?.email;
              const monthPrize = activeMonth !== "all" ? entry.month_prizes?.[activeMonth] : null;
              const weeksToShow = activeMonth === "all" ? INTERN_WEEKS.map((w) => w.week) : monthWeeks(activeMonth);

              return (
                <div key={entry.id}>
                  <div
                    onClick={() => setExpanded(expanded === entry.id ? null : entry.id)}
                    style={{ display: "flex", alignItems: "center", gap: 16, padding: "16px 20px", background: isMe ? "#FFFBEA" : "#fff", border: `2px solid ${rb ? "#000" : "#ddd"}`, boxShadow: rb ? `4px 4px 0 ${rb.bg}` : isMe ? "3px 3px 0 #F5C400" : "none", cursor: "pointer", transition: "box-shadow 0.1s" }}
                    onMouseEnter={(e) => { if (!rb && !isMe) e.currentTarget.style.borderColor = "#000"; }}
                    onMouseLeave={(e) => { if (!rb && !isMe) e.currentTarget.style.borderColor = "#ddd"; }}
                  >
                    {/* Rank badge */}
                    <div style={{ width: 40, height: 40, display: "flex", alignItems: "center", justifyContent: "center", fontWeight: 900, fontSize: rb ? 20 : 14, background: rb ? rb.bg : "#F5F5F5", border: `2px solid ${rb ? "#000" : "#ddd"}`, flexShrink: 0 }}>
                      {rb ? rb.label : `#${rank}`}
                    </div>

                    {/* Name */}
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                        <p style={{ fontWeight: 800, fontSize: 14, color: "#000" }}>{entry.email.split("@")[0]}</p>
                        {isMe && <span style={{ background: "#F5C400", color: "#000", border: "1px solid #000", fontSize: 9, fontWeight: 900, padding: "2px 6px", textTransform: "uppercase" }}>You</span>}
                        {monthPrize && monthPrize.rank <= 3 && (
                          <span style={{ background: RANK_BADGE[monthPrize.rank]?.bg, border: "1px solid #000", fontSize: 9, fontWeight: 900, padding: "2px 8px", textTransform: "uppercase" }}>
                            {["🥇", "🥈", "🥉"][monthPrize.rank - 1]} +₹{monthPrize.prize} prize
                          </span>
                        )}
                      </div>
                      <p style={{ fontSize: 11, color: "#aaa" }}>{entry.email}</p>
                    </div>

                    {/* Stats */}
                    <div style={{ display: "flex", gap: 20, flexShrink: 0, flexWrap: "wrap" }}>
                      <div style={{ textAlign: "right" }}>
                        <p style={{ fontSize: 10, fontWeight: 700, textTransform: "uppercase", color: "#aaa" }}>Base</p>
                        <p style={{ fontWeight: 800, fontSize: 14 }}>₹{activeMonth === "all" ? entry.total_base : monthWeeks(activeMonth).reduce((s, w) => s + (entry.weeks[w]?.base ?? 0), 0)}</p>
                      </div>
                      <div style={{ textAlign: "right" }}>
                        <p style={{ fontSize: 10, fontWeight: 700, textTransform: "uppercase", color: "#aaa" }}>Bonus</p>
                        <p style={{ fontWeight: 800, fontSize: 14, color: "#000", background: "#F5C400", padding: "0 4px" }}>
                          +₹{activeMonth === "all" ? entry.total_brownie + entry.total_manual : monthWeeks(activeMonth).reduce((s, w) => s + (entry.weeks[w]?.brownie ?? 0) + (entry.weeks[w]?.manual ?? 0), 0)}
                        </p>
                      </div>
                      <div style={{ textAlign: "right", borderLeft: "2px solid #000", paddingLeft: 16 }}>
                        <p style={{ fontSize: 10, fontWeight: 700, textTransform: "uppercase", color: "#aaa" }}>Total</p>
                        <p style={{ fontWeight: 900, fontSize: 20, color: "#000" }}>₹{displayTotal}</p>
                      </div>
                    </div>
                    <span style={{ color: "#aaa", fontSize: 11, flexShrink: 0 }}>{expanded === entry.id ? "▲" : "▼"}</span>
                  </div>

                  {/* Expanded breakdown */}
                  {expanded === entry.id && (
                    <div style={{ background: "#FAFAFA", border: "2px solid #ddd", borderTop: "none", padding: "16px 20px" }}>
                      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill,minmax(140px,1fr))", gap: 8 }}>
                        {weeksToShow.map((w) => {
                          const ws = entry.weeks[w];
                          const wd = INTERN_WEEKS.find((x) => x.week === w)!;
                          const done = ws?.tasks_done?.filter(Boolean).length ?? 0;
                          const total = ws?.tasks_done?.length ?? wd.milestones.length;
                          return (
                            <div key={w} style={{ padding: "10px 12px", background: "#fff", border: `2px solid ${ws ? "#000" : "#eee"}`, boxShadow: ws ? "2px 2px 0 #F5C400" : "none" }}>
                              <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6 }}>
                                <span style={{ background: ws ? "#F5C400" : "#f0f0f0", color: ws ? "#000" : "#aaa", fontSize: 10, fontWeight: 900, padding: "2px 6px", border: ws ? "1px solid #000" : "none" }}>W{w}</span>
                                <span style={{ fontSize: 10, color: "#aaa" }}>{wd.target}</span>
                              </div>
                              {ws ? (
                                <>
                                  <div style={{ fontSize: 10, color: "#888" }}>{done}/{total} tasks</div>
                                  <div style={{ fontSize: 13, fontWeight: 900 }}>₹{ws.base}</div>
                                  {ws.brownie > 0 && <div style={{ fontSize: 11, fontWeight: 700, background: "#F5C400", display: "inline-block", padding: "0 4px" }}>+₹{ws.brownie}</div>}
                                  {ws.manual > 0 && <div style={{ fontSize: 11, color: "#555" }}>+₹{ws.manual} manual</div>}
                                  {ws.manual_note && <div style={{ fontSize: 10, color: "#888", marginTop: 2, fontStyle: "italic" }}>{ws.manual_note}</div>}
                                </>
                              ) : (
                                <div style={{ fontSize: 11, color: "#ccc", fontWeight: 700 }}>Pending</div>
                              )}
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
