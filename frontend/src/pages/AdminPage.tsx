import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import { useAuth } from "../context/AuthContext";
import { INTERN_WEEKS } from "../data/internWeeks";

interface UserStats {
  id: string;
  email: string;
  is_admin: boolean;
  limits: Record<string, number>;
  usage: Record<string, { count: number; input_tokens: number; output_tokens: number; cost_usd: number }>;
  total_cost_usd: number;
  created_at: string;
}

const FEATURES = ["resume", "linkedin", "readme", "portfolio"] as const;

function authH(token: string | null) {
  return token ? { Authorization: `Bearer ${token}` } : {};
}

// ── Shared input style ────────────────────────────────────────────────────────
const inputStyle = { background: "#FAFAFA", border: "2px solid #000", color: "#000", outline: "none" as const };
const btnYellow = { background: "#F5C400", color: "#000", border: "2px solid #000", boxShadow: "3px 3px 0 #000", cursor: "pointer" as const, fontWeight: 800, textTransform: "uppercase" as const, fontSize: 12, letterSpacing: "0.05em" };
const btnOutline = { background: "transparent", border: "2px solid #000", color: "#000", cursor: "pointer" as const, fontWeight: 800, textTransform: "uppercase" as const, fontSize: 11 };

// ── Tab: Platform Usage ───────────────────────────────────────────────────────
function UsageTab({ users, token, loading, onRefresh }: { users: UserStats[]; token: string | null; loading: boolean; onRefresh: () => void }) {
  const [newEmail, setNewEmail] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [newIsAdmin, setNewIsAdmin] = useState(false);
  const [creating, setCreating] = useState(false);
  const [createError, setCreateError] = useState("");
  const [editLimits, setEditLimits] = useState<Record<string, Record<string, number>>>({});

  async function createUser() {
    setCreateError(""); setCreating(true);
    try {
      await axios.post("/api/admin/users", { email: newEmail, password: newPassword, is_admin: newIsAdmin }, { headers: authH(token) });
      setNewEmail(""); setNewPassword(""); setNewIsAdmin(false); onRefresh();
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail;
      setCreateError(msg || "Failed to create user.");
    } finally { setCreating(false); }
  }

  async function updateLimits(userId: string) {
    const limits = editLimits[userId]; if (!limits) return;
    await axios.patch(`/api/admin/users/${userId}/limits`, { limits }, { headers: authH(token) }); onRefresh();
  }

  async function deleteUser(userId: string) {
    if (!confirm("Delete this user?")) return;
    await axios.delete(`/api/admin/users/${userId}`, { headers: authH(token) }); onRefresh();
  }

  function setLimit(userId: string, feature: string, value: number) {
    setEditLimits((prev) => ({ ...prev, [userId]: { ...(prev[userId] || {}), [feature]: value } }));
  }

  return (
    <div>
      {/* Add Student */}
      <div className="p-6 mb-6" style={{ background: "#fff", border: "3px solid #000", boxShadow: "5px 5px 0 #F5C400" }}>
        <h2 className="text-lg font-black uppercase mb-4">Add Student</h2>
        {createError && <p className="text-xs font-bold mb-3" style={{ color: "#dc2626" }}>{createError}</p>}
        <div className="flex flex-wrap gap-3 items-end">
          <div>
            <label className="block text-xs font-black uppercase mb-1 text-gray-600">Email</label>
            <input type="email" value={newEmail} onChange={(e) => setNewEmail(e.target.value)}
              className="px-3 py-2 text-sm" style={{ ...inputStyle, width: 220 }} placeholder="student@example.com" />
          </div>
          <div>
            <label className="block text-xs font-black uppercase mb-1 text-gray-600">Password</label>
            <input type="password" value={newPassword} onChange={(e) => setNewPassword(e.target.value)}
              className="px-3 py-2 text-sm" style={{ ...inputStyle, width: 160 }} placeholder="••••••••" />
          </div>
          <label className="flex items-center gap-2 cursor-pointer">
            <input type="checkbox" checked={newIsAdmin} onChange={(e) => setNewIsAdmin(e.target.checked)} style={{ accentColor: "#F5C400" }} />
            <span className="text-xs font-black uppercase text-gray-500">Admin</span>
          </label>
          <button onClick={createUser} disabled={creating || !newEmail || !newPassword}
            className="px-5 py-2" style={{ ...btnYellow, opacity: creating ? 0.7 : 1 }}>
            {creating ? "Adding..." : "Add Student"}
          </button>
        </div>
      </div>

      {loading ? <p className="text-center font-black uppercase text-gray-400">Loading...</p>
        : users.length === 0 ? <p className="text-center font-black uppercase text-gray-400">No students yet.</p>
        : (
          <div className="flex flex-col gap-4">
            {users.map((u) => {
              const limits = editLimits[u.id] || u.limits;
              return (
                <div key={u.id} className="p-5" style={{ background: "#fff", border: "2px solid #000", boxShadow: "3px 3px 0 #ddd" }}>
                  <div className="flex items-start justify-between mb-4">
                    <div>
                      <p className="font-black text-sm uppercase">{u.email}</p>
                      <p className="text-xs mt-0.5 text-gray-400">
                        Joined: {u.created_at ? new Date(u.created_at).toLocaleDateString() : "—"}
                        &nbsp;·&nbsp;Cost: <strong>${u.total_cost_usd.toFixed(4)}</strong>
                      </p>
                    </div>
                    <button onClick={() => deleteUser(u.id)} className="text-xs px-3 py-1"
                      style={{ border: "2px solid #dc2626", color: "#dc2626", background: "transparent", cursor: "pointer", fontWeight: 800, textTransform: "uppercase" }}>Delete</button>
                  </div>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                    {FEATURES.map((f) => {
                      const usage = u.usage?.[f] || { count: 0, cost_usd: 0 };
                      const lim = limits[f] ?? 50;
                      const pct = Math.min(100, (usage.count / lim) * 100);
                      return (
                        <div key={f} className="p-3" style={{ background: "#FAFAFA", border: "2px solid #000" }}>
                          <p className="text-xs font-black uppercase mb-2" style={{ color: "#F5C400", WebkitTextStroke: "0.5px #000" }}>{f}</p>
                          <div className="h-2 mb-2" style={{ background: "#eee", border: "1px solid #000" }}>
                            <div className="h-full" style={{ width: `${pct}%`, background: pct >= 100 ? "#dc2626" : "#F5C400" }} />
                          </div>
                          <p className="text-xs mb-1 text-gray-500">{usage.count} / {lim}</p>
                          <p className="text-xs mb-2 text-gray-400">${(usage.cost_usd || 0).toFixed(4)}</p>
                          <div className="flex items-center gap-1">
                            <input type="number" min={0} value={lim} onChange={(e) => setLimit(u.id, f, parseInt(e.target.value) || 0)}
                              className="w-16 px-2 py-1 text-xs" style={inputStyle} />
                            <button onClick={() => updateLimits(u.id)} className="px-2 py-1 text-xs"
                              style={{ background: "#F5C400", color: "#000", border: "1px solid #000", cursor: "pointer", fontWeight: 800 }}>Set</button>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              );
            })}
          </div>
        )}
    </div>
  );
}

// ── Tab: Leaderboard Evaluation ───────────────────────────────────────────────
function EvalTab({ users, token }: { users: UserStats[]; token: string | null }) {
  const [selectedUser, setSelectedUser] = useState("");
  const [selectedWeek, setSelectedWeek] = useState(1);
  const [tasksDone, setTasksDone] = useState<boolean[]>([]);
  const [brownieBonus, setBrownieBonus] = useState(0);
  const [manualBonus, setManualBonus] = useState(0);
  const [manualNote, setManualNote] = useState("");
  const [saving, setSaving] = useState(false);
  const [saveMsg, setSaveMsg] = useState("");
  const [existingEvals, setExistingEvals] = useState<Record<number, { tasks_done: boolean[]; brownie_bonus: number; manual_bonus: number; manual_note: string }>>({});

  const weekDef = INTERN_WEEKS.find((w) => w.week === selectedWeek)!;

  useEffect(() => {
    const existing = existingEvals[selectedWeek];
    if (existing) {
      setTasksDone(existing.tasks_done.length === weekDef.milestones.length ? existing.tasks_done : Array(weekDef.milestones.length).fill(false));
      setBrownieBonus(existing.brownie_bonus); setManualBonus(existing.manual_bonus); setManualNote(existing.manual_note);
    } else {
      setTasksDone(Array(weekDef.milestones.length).fill(false));
      setBrownieBonus(0); setManualBonus(0); setManualNote("");
    }
  }, [selectedWeek, existingEvals]);

  useEffect(() => {
    if (!selectedUser) return;
    axios.get(`/api/leaderboard/evaluations/${selectedUser}`, { headers: authH(token) })
      .then((r) => { const map: typeof existingEvals = {}; for (const ev of r.data) map[ev.week] = ev; setExistingEvals(map); })
      .catch(() => setExistingEvals({}));
  }, [selectedUser]);

  const doneCount = tasksDone.filter(Boolean).length;
  const baseEarned = Math.round((doneCount / (weekDef?.milestones.length || 1)) * weekDef.baseWeekly);
  const totalWeekEarned = baseEarned + brownieBonus + manualBonus;

  async function save() {
    if (!selectedUser) return;
    setSaving(true); setSaveMsg("");
    try {
      await axios.post("/api/leaderboard/evaluate", { user_id: selectedUser, week: selectedWeek, tasks_done: tasksDone, brownie_bonus: brownieBonus, manual_bonus: manualBonus, manual_note: manualNote }, { headers: authH(token) });
      setSaveMsg("Saved!");
      const r = await axios.get(`/api/leaderboard/evaluations/${selectedUser}`, { headers: authH(token) });
      const map: typeof existingEvals = {}; for (const ev of r.data) map[ev.week] = ev; setExistingEvals(map);
    } catch { setSaveMsg("Error saving."); }
    finally { setSaving(false); setTimeout(() => setSaveMsg(""), 3000); }
  }

  return (
    <div>
      <div className="p-6 mb-6" style={{ background: "#fff", border: "3px solid #000", boxShadow: "5px 5px 0 #F5C400" }}>
        <h2 className="text-lg font-black uppercase mb-4">Weekly Evaluation</h2>
        <div className="flex flex-wrap gap-4 items-end mb-6">
          <div>
            <label className="block text-xs font-black uppercase mb-1 text-gray-500">Student</label>
            <select value={selectedUser} onChange={(e) => setSelectedUser(e.target.value)}
              className="px-3 py-2 text-sm" style={{ ...inputStyle, minWidth: 220 }}>
              <option value="">— Select student —</option>
              {users.map((u) => <option key={u.id} value={u.id}>{u.email}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-xs font-black uppercase mb-1 text-gray-500">Week</label>
            <select value={selectedWeek} onChange={(e) => setSelectedWeek(Number(e.target.value))}
              className="px-3 py-2 text-sm" style={{ ...inputStyle }}>
              {INTERN_WEEKS.map((w) => (
                <option key={w.week} value={w.week}>Week {w.week} — {w.target} {existingEvals[w.week] ? "✓" : ""}</option>
              ))}
            </select>
          </div>
        </div>

        {selectedUser && (
          <>
            <div className="mb-4 p-3" style={{ background: "#FFFBEA", border: "2px solid #000" }}>
              <div className="flex items-center gap-3 flex-wrap">
                <span className="text-xs font-black uppercase px-2 py-1" style={{ background: "#F5C400", border: "1px solid #000" }}>Month {weekDef.month} · Week {weekDef.week}</span>
                <span className="text-xs font-bold text-gray-500">Target: {weekDef.target}</span>
                <span className="text-xs font-bold text-gray-400">Full base: ₹{weekDef.baseWeekly}</span>
              </div>
            </div>

            <div className="mb-5">
              <p className="text-xs font-black uppercase mb-3 text-gray-500">{doneCount}/{weekDef.milestones.length} tasks completed</p>
              <div className="flex flex-col gap-2">
                {weekDef.milestones.map((m, i) => (
                  <label key={i} className="flex items-start gap-3 cursor-pointer p-3"
                    style={{ background: tasksDone[i] ? "#FFFBEA" : "#FAFAFA", border: `2px solid ${tasksDone[i] ? "#000" : "#ddd"}` }}>
                    <input type="checkbox" checked={!!tasksDone[i]} onChange={() => setTasksDone((p) => p.map((v, idx) => idx === i ? !v : v))}
                      style={{ accentColor: "#F5C400", marginTop: 2, flexShrink: 0 }} />
                    <span className="text-sm font-medium" style={{ color: tasksDone[i] ? "#000" : "#888" }}>{m}</span>
                    {tasksDone[i] && <span className="ml-auto text-xs font-black" style={{ color: "#F5C400", WebkitTextStroke: "0.5px #000", flexShrink: 0 }}>✓ Done</span>}
                  </label>
                ))}
              </div>
            </div>

            <div className="flex flex-wrap gap-4 mb-5">
              <div>
                <label className="block text-xs font-black uppercase mb-1">Brownie Bonus (₹)</label>
                <input type="number" min={0} value={brownieBonus} onChange={(e) => setBrownieBonus(Number(e.target.value))}
                  className="px-3 py-2 text-sm w-32" style={inputStyle} />
                <p className="text-xs mt-1 text-gray-400">Extra students, events, active days…</p>
              </div>
              <div>
                <label className="block text-xs font-black uppercase mb-1">Manual Bonus (₹)</label>
                <input type="number" min={0} value={manualBonus} onChange={(e) => setManualBonus(Number(e.target.value))}
                  className="px-3 py-2 text-sm w-32" style={inputStyle} />
              </div>
              <div style={{ flex: 1, minWidth: 200 }}>
                <label className="block text-xs font-black uppercase mb-1">Note (optional)</label>
                <input type="text" value={manualNote} onChange={(e) => setManualNote(e.target.value)}
                  className="px-3 py-2 text-sm w-full" style={inputStyle} placeholder="Reason for manual bonus…" />
              </div>
            </div>

            <div className="flex items-center justify-between flex-wrap gap-4 p-4" style={{ background: "#FFFBEA", border: "2px solid #000" }}>
              <div className="flex gap-8">
                <div><p className="text-xs font-black uppercase text-gray-400">Base</p><p className="text-xl font-black">₹{baseEarned}</p></div>
                <div><p className="text-xs font-black uppercase text-gray-400">Bonus</p><p className="text-xl font-black" style={{ color: "#F5C400", WebkitTextStroke: "1px #000" }}>+₹{brownieBonus + manualBonus}</p></div>
                <div style={{ borderLeft: "2px solid #000", paddingLeft: 20 }}>
                  <p className="text-xs font-black uppercase text-gray-400">Week Total</p>
                  <p className="text-2xl font-black">₹{totalWeekEarned}</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                {saveMsg && <span className="text-xs font-black uppercase" style={{ color: saveMsg === "Saved!" ? "#16a34a" : "#dc2626" }}>{saveMsg}</span>}
                <button onClick={save} disabled={saving} className="px-6 py-3" style={{ ...btnYellow, opacity: saving ? 0.7 : 1 }}>
                  {saving ? "Saving…" : "Save Evaluation"}
                </button>
              </div>
            </div>
          </>
        )}
      </div>

      {selectedUser && (
        <div className="p-5" style={{ background: "#fff", border: "2px solid #000" }}>
          <p className="text-xs font-black uppercase mb-4 text-gray-400">All Weeks — click to jump</p>
          <div className="grid grid-cols-4 sm:grid-cols-6 gap-2">
            {INTERN_WEEKS.map((w) => {
              const ev = existingEvals[w.week];
              const done = ev?.tasks_done?.filter(Boolean).length ?? 0;
              const base = ev ? Math.round((done / w.milestones.length) * w.baseWeekly) : 0;
              const bonus = ev ? (ev.brownie_bonus + ev.manual_bonus) : 0;
              return (
                <button key={w.week} onClick={() => setSelectedWeek(w.week)} className="p-3 text-left"
                  style={{ background: selectedWeek === w.week ? "#FFFBEA" : "#FAFAFA", border: `2px solid ${selectedWeek === w.week ? "#000" : ev ? "#F5C400" : "#ddd"}`, cursor: "pointer", boxShadow: selectedWeek === w.week ? "3px 3px 0 #000" : "none" }}>
                  <p className="text-xs font-black" style={{ color: ev ? "#000" : "#bbb" }}>W{w.week}</p>
                  {ev ? <><p className="text-xs text-gray-500">{done}/{w.milestones.length}</p><p className="text-xs font-black">₹{base + bonus}</p></> : <p className="text-xs text-gray-300">Pending</p>}
                </button>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}

// ── Main ──────────────────────────────────────────────────────────────────────
export default function AdminPage() {
  const { user, token } = useAuth();
  const navigate = useNavigate();
  const [users, setUsers] = useState<UserStats[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"usage" | "eval">("usage");

  useEffect(() => {
    if (!user?.is_admin) { navigate("/"); return; }
    fetchUsers();
  }, [user]);

  async function fetchUsers() {
    try {
      const res = await axios.get("/api/admin/users", { headers: authH(token) });
      setUsers(res.data.filter((u: UserStats) => !u.is_admin));
    } finally { setLoading(false); }
  }

  if (!user?.is_admin) return null;

  return (
    <div className="min-h-screen p-6" style={{ background: "#FFFFFF" }}>
      <div className="max-w-7xl mx-auto">
        <div className="mb-6">
          <h1 className="text-3xl font-black uppercase tracking-tighter">Admin Dashboard</h1>
          <p className="text-sm font-bold uppercase mt-1 text-gray-400">
            {users.length} students · Total cost: ${users.reduce((s, u) => s + u.total_cost_usd, 0).toFixed(4)}
          </p>
        </div>

        <div className="flex gap-2 mb-6">
          {([["usage", "Platform Usage"], ["eval", "Leaderboard Evaluation"]] as const).map(([tab, label]) => (
            <button key={tab} onClick={() => setActiveTab(tab)} className="px-5 py-2 text-xs font-black uppercase tracking-wider"
              style={{ background: activeTab === tab ? "#F5C400" : "#fff", color: "#000", border: `2px solid #000`, boxShadow: activeTab === tab ? "3px 3px 0 #000" : "none", cursor: "pointer" }}>
              {label}
            </button>
          ))}
        </div>

        {activeTab === "usage"
          ? <UsageTab users={users} token={token} loading={loading} onRefresh={fetchUsers} />
          : <EvalTab users={users} token={token} />}
      </div>
    </div>
  );
}
