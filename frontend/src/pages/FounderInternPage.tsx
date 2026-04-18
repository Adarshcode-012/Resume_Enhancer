const MONTHS = [
  {
    num: "01",
    title: "Build the Base",
    stipend: "₹3,000",
    weeks: [
      {
        week: 1,
        target: "30 students",
        milestones: [
          "Create WhatsApp community group",
          "Add 30 students from your college",
          "Introduce Mamlesh & Upstride",
          "Start career conversations + goals",
          "Post 1 structured discussion",
        ],
      },
      {
        week: 2,
        target: "50 students",
        milestones: [
          "Grow group to 50 students",
          "Daily engagement — questions, polls",
          "Post weekly event/webinar announcement",
          "Collect minimum 8 resumes",
          "Identify 2–3 active students",
        ],
      },
      {
        week: 3,
        target: "80 students",
        milestones: [
          "Grow group to 80 students",
          "Start peer discussions (students helping students)",
          "Share real internship & project opportunities",
          "Collect 15+ resumes",
          "Shortlist top contributors",
        ],
      },
      {
        week: 4,
        target: "100 students",
        milestones: [
          "Grow group to 100 students",
          "Conduct one informal group session / Q&A",
          "Push resumes to 20+ total",
          "Identify potential leaders in the group",
          "Submit first activity report",
        ],
      },
    ],
  },
  {
    num: "02",
    title: "Engagement + Ownership",
    stipend: "₹5,000",
    weeks: [
      {
        week: 5,
        target: "130 students",
        milestones: [
          "Expand group to 130 students",
          "Assign small roles to active members",
          "Start weekly themes (resume, projects, coding…)",
          "Introduce 'Student Spotlight'",
        ],
      },
      {
        week: 6,
        target: "160 students",
        milestones: [
          "Expand to 160 students",
          "Conduct 1 structured session (mock interview / resume review)",
          "Collect total 30+ resumes",
          "Start identifying hackathon participants",
        ],
      },
      {
        week: 7,
        target: "200 students",
        milestones: [
          "Expand to 200 students",
          "Plan an unofficial college hackathon",
          "Build team participation inside group",
          "Share learning resources actively",
        ],
      },
      {
        week: 8,
        target: "240 students",
        milestones: [
          "Expand to 240 students",
          "Execute mini-hackathon",
          "Identify winners & push for Upstride opportunities",
          "Submit performance report",
        ],
      },
    ],
  },
  {
    num: "03",
    title: "Leadership + Impact",
    stipend: "₹7,000",
    weeks: [
      {
        week: 9,
        target: "280 students",
        milestones: [
          "Expand to 280 students",
          "Build structured community (separate topics/channels)",
          "Assign moderators from active students",
          "Start mentorship discussions",
        ],
      },
      {
        week: 10,
        target: "320 students",
        milestones: [
          "Expand to 320 students",
          "Conduct second hackathon or major event",
          "Cross-college collaboration if possible",
          "Push 50+ total resumes",
        ],
      },
      {
        week: 11,
        target: "370 students",
        milestones: [
          "Expand to 370 students",
          "Create strong engagement loops (daily activity)",
          "Identify top 10 performers from community",
          "Recommend candidates for internships",
        ],
      },
      {
        week: 12,
        target: "400+ students",
        milestones: [
          "Expand to 400+ students",
          "Build a self-sustaining student ecosystem",
          "Final report: students, resumes, events, placements",
        ],
      },
    ],
  },
];

const RESPONSIBILITIES = [
  {
    icon: "🏗️",
    title: "Community Building",
    points: [
      "Create and grow a strong student network",
      "Maintain daily activity inside the group",
      "Ensure discussions stay useful, not noise",
    ],
  },
  {
    icon: "🎯",
    title: "Student Exposure",
    points: [
      "Share real opportunities — internships, hackathons, projects",
      "Help students understand industry expectations",
      "Push them to take action, not just consume content",
    ],
  },
  {
    icon: "🔍",
    title: "Talent Identification",
    points: [
      "Identify high-potential students",
      "Collect and review resumes",
      "Recommend candidates to Upstride",
    ],
  },
  {
    icon: "⚡",
    title: "Event Execution",
    points: [
      "Organize informal hackathons inside college",
      "Encourage participation and teamwork",
      "Ensure winners get recognition, cash prize, or opportunities",
    ],
  },
  {
    icon: "🌱",
    title: "Leadership Development",
    points: [
      "Build student leaders within the group",
      "Delegate responsibilities",
      "Create a system that scales beyond one person",
    ],
  },
  {
    icon: "🏷️",
    title: "Brand Representation",
    points: [
      "Represent Upstride in your college",
      "Communicate vision clearly",
      "Maintain credibility and consistency",
    ],
  },
];

const BROWNIE_RULES = [
  {
    trigger: "Hit weekly student target early (before Day 5)",
    bonus: "+₹100",
    example: "Week 1 target is 30 — hit it by Day 3 or 4",
  },
  {
    trigger: "Add 20 extra students beyond the weekly target",
    bonus: "+₹50",
    example: "Week 1 target 30, you add 50 — that's 20 extra = ₹50",
  },
  {
    trigger: "Get 10 registrations from your community for a weekly event",
    bonus: "+₹75",
    example: "10 students from your group register for an Upstride webinar or session",
  },
  {
    trigger: "Keep 10 active conversations going in a week",
    bonus: "+₹50",
    example: "10 meaningful replies, polls, or discussion threads that week",
  },
  {
    trigger: "Hackathon successfully executed",
    bonus: "+₹300",
    example: "Even a small 10-team internal college hackathon counts",
  },
  {
    trigger: "5 extra resumes beyond the weekly resume target",
    bonus: "+₹50",
    example: "Week 3 target 15 resumes, you collect 20 → +₹50",
  },
];

const PLATFORM_TOOLS = [
  {
    icon: "📄",
    title: "Resume Enhancer",
    desc: "Upload any resume (PDF/DOCX) → AI rewrites every bullet point with action verbs, quantified impact, and ATS keywords. Students get a polished, interview-ready resume in 30 seconds.",
  },
  {
    icon: "🎯",
    title: "ATS Score Checker",
    desc: "Paste any job description → instantly see how well the resume matches. Get a keyword gap report to fix before applying.",
  },
  {
    icon: "💼",
    title: "LinkedIn Profile Review",
    desc: "Upload LinkedIn PDF → AI scores every section (headline, summary, experience, skills, projects, certifications) out of 100 and rewrites the weak ones.",
  },
  {
    icon: "🤖",
    title: "GitHub README Generator",
    desc: "From resume data, auto-generate a stunning GitHub profile README.md with skills, experience timeline, and project showcase.",
  },
  {
    icon: "🌐",
    title: "Portfolio Website Generator",
    desc: "One click → get a fully coded, responsive personal portfolio HTML page. 10 colour themes. Download and host anywhere for free.",
  },
];

export default function FounderInternPage() {
  return (
    <div style={{ background: "#FFFFFF", color: "#000", fontFamily: "'Space Grotesk', sans-serif" }}>

      {/* ── HERO ── */}
      <section style={{ maxWidth: 900, margin: "0 auto", padding: "60px 24px 40px" }}>
        <div
          style={{
            display: "inline-block",
            background: "#F5C400",
            color: "#000",
            padding: "6px 16px",
            fontSize: 11,
            fontWeight: 800,
            textTransform: "uppercase",
            letterSpacing: "0.15em",
            marginBottom: 20,
          }}
        >
          12-Week Program · Paid Internship
        </div>

        <h1
          style={{
            fontSize: "clamp(36px, 6vw, 72px)",
            fontWeight: 900,
            lineHeight: 1,
            textTransform: "uppercase",
            letterSpacing: "-0.03em",
            marginBottom: 16,
          }}
        >
          Founder's Office
          <br />
          <span style={{ color: "#F5C400" }}>Intern Program</span>
        </h1>

        <p style={{ fontSize: 16, color: "#555", maxWidth: 580, lineHeight: 1.7, marginBottom: 32 }}>
          You won't just run errands. You will build a student movement from the ground up —
          one community, one hackathon, one leader at a time. This is real work, real impact,
          real money.
        </p>

        <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
          {[
            { label: "Duration", value: "12 Weeks" },
            { label: "Total Stipend", value: "₹15,000 base" },
            { label: "Bonus Potential", value: "₹5,000+" },
            { label: "Mode", value: "Remote / Campus" },
          ].map((s) => (
            <div
              key={s.label}
              style={{
                padding: "12px 20px",
                background: "#FFFFFF",
                border: "2px solid #F5C400",
                boxShadow: "3px 3px 0 #F5C400",
              }}
            >
              <p style={{ fontSize: 10, fontWeight: 800, textTransform: "uppercase", color: "#F5C400", marginBottom: 2 }}>
                {s.label}
              </p>
              <p style={{ fontSize: 16, fontWeight: 800, color: "#000" }}>{s.value}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ── WHAT IS THIS ── */}
      <section style={{ maxWidth: 900, margin: "0 auto", padding: "20px 24px 40px" }}>
        <div
          style={{
            padding: "32px",
            background: "#FFFFFF",
            border: "3px solid #fff",
            boxShadow: "6px 6px 0 #fff",
          }}
        >
          <h2 style={{ fontSize: 22, fontWeight: 900, textTransform: "uppercase", marginBottom: 16, color: "#F5C400" }}>
            What is This?
          </h2>
          <p style={{ color: "#555", lineHeight: 1.8, fontSize: 15, marginBottom: 12 }}>
            Upstride is building the largest AI-powered career platform for students in India.
            As a <strong style={{ color: "#000" }}>Founder's Office Intern</strong>, you become
            the face of Upstride at your college.
          </p>
          <p style={{ color: "#555", lineHeight: 1.8, fontSize: 15, marginBottom: 12 }}>
            Your job is to build a student community, collect resumes, run hackathons, identify
            talented students, and create a system that keeps running even when you step away.
          </p>
          <p style={{ color: "#555", lineHeight: 1.8, fontSize: 15 }}>
            You get direct access to Upstride's AI tools — use them to help your community,
            demonstrate value, and onboard students.{" "}
            <strong style={{ color: "#F5C400" }}>
              The more you deliver, the more you earn.
            </strong>
          </p>
        </div>
      </section>

      {/* ── PLATFORM TOOLS ── */}
      <section style={{ maxWidth: 900, margin: "0 auto", padding: "20px 24px 40px" }}>
        <h2
          style={{
            fontSize: 22,
            fontWeight: 900,
            textTransform: "uppercase",
            borderBottom: "3px solid #F5C400",
            paddingBottom: 12,
            marginBottom: 24,
          }}
        >
          How the Platform Works
        </h2>
        <p style={{ color: "#444", fontSize: 13, marginBottom: 20, fontWeight: 700, textTransform: "uppercase", letterSpacing: "0.1em" }}>
          You get access to all 5 tools — use them to show students what AI can do for their career
        </p>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(260px, 1fr))", gap: 16 }}>
          {PLATFORM_TOOLS.map((t) => (
            <div
              key={t.title}
              style={{
                padding: "20px",
                background: "#FFFFFF",
                border: "2px solid #000",
                transition: "border-color 0.15s, box-shadow 0.15s",
                cursor: "default",
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.borderColor = "#F5C400";
                e.currentTarget.style.boxShadow = "4px 4px 0 #F5C400";
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.borderColor = "#1e1e1e";
                e.currentTarget.style.boxShadow = "none";
              }}
            >
              <span style={{ fontSize: 28, display: "block", marginBottom: 10 }}>{t.icon}</span>
              <p style={{ fontWeight: 800, fontSize: 14, textTransform: "uppercase", color: "#F5C400", marginBottom: 8 }}>
                {t.title}
              </p>
              <p style={{ fontSize: 13, color: "#444", lineHeight: 1.6 }}>{t.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ── BROWNIE POINTS ── */}
      <section style={{ maxWidth: 900, margin: "0 auto", padding: "20px 24px 40px" }}>
        <div
          style={{
            padding: "32px",
            background: "#FFFBEA",
            border: "3px solid #F5C400",
            boxShadow: "6px 6px 0 #F5C400",
          }}
        >
          <div style={{ display: "flex", alignItems: "flex-start", justifyContent: "space-between", flexWrap: "wrap", gap: 12, marginBottom: 24 }}>
            <div>
              <h2 style={{ fontSize: 22, fontWeight: 900, textTransform: "uppercase", color: "#F5C400", marginBottom: 6 }}>
                Brownie Points — Bonus System
              </h2>
              <p style={{ color: "#555", fontSize: 13 }}>
                Every week you beat the target, you earn extra cash on top of the monthly stipend.
              </p>
            </div>
            <div
              style={{
                background: "#F5C400",
                color: "#000",
                padding: "8px 16px",
                fontWeight: 900,
                fontSize: 13,
                textTransform: "uppercase",
                flexShrink: 0,
              }}
            >
              Unlimited per Week
            </div>
          </div>

          {/* Example callout */}
          <div
            style={{
              background: "#FFFBEA",
              border: "2px dashed #F5C400",
              padding: "16px 20px",
              marginBottom: 24,
              display: "flex",
              gap: 16,
              alignItems: "flex-start",
            }}
          >
            <span style={{ fontSize: 28, flexShrink: 0 }}>💡</span>
            <div>
              <p style={{ fontWeight: 800, fontSize: 14, color: "#F5C400", marginBottom: 4 }}>
                Real Example — Week 1
              </p>
              <p style={{ fontSize: 13, color: "#555", lineHeight: 1.9 }}>
                Week 1 target = 30 students. You add <strong style={{ color: "#000" }}>50 students</strong> by Day 3.<br />
                → Hit early (before Day 5): <strong style={{ background: "#F5C400", color: "#000", padding: "0 4px" }}>+₹100</strong><br />
                → 20 extra students beyond target: <strong style={{ background: "#F5C400", color: "#000", padding: "0 4px" }}>+₹50</strong><br />
                → 10 event registrations from group: <strong style={{ background: "#F5C400", color: "#000", padding: "0 4px" }}>+₹75</strong><br />
                → 10 active conversations in the week: <strong style={{ background: "#F5C400", color: "#000", padding: "0 4px" }}>+₹50</strong><br />
                → Total bonus this week: <strong style={{ background: "#000", color: "#F5C400", fontSize: 15, padding: "1px 8px" }}>₹275 extra</strong>
              </p>
            </div>
          </div>

          <div style={{ display: "grid", gap: 10 }}>
            {BROWNIE_RULES.map((r, i) => (
              <div
                key={i}
                style={{
                  display: "flex",
                  alignItems: "flex-start",
                  justifyContent: "space-between",
                  gap: 16,
                  padding: "14px 16px",
                  background: "#FFFFFF",
                  border: "1px solid #e0e0e0",
                  flexWrap: "wrap",
                }}
              >
                <div style={{ flex: 1 }}>
                  <p style={{ fontWeight: 700, fontSize: 14, color: "#000", marginBottom: 4 }}>{r.trigger}</p>
                  <p style={{ fontSize: 12, color: "#444" }}>{r.example}</p>
                </div>
                <div
                  style={{
                    background: "#F5C400",
                    color: "#000",
                    padding: "6px 14px",
                    fontWeight: 900,
                    fontSize: 14,
                    whiteSpace: "nowrap",
                    flexShrink: 0,
                  }}
                >
                  {r.bonus}
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── 12-WEEK ROADMAP ── */}
      <section style={{ maxWidth: 900, margin: "0 auto", padding: "20px 24px 40px" }}>
        <h2
          style={{
            fontSize: 22,
            fontWeight: 900,
            textTransform: "uppercase",
            borderBottom: "3px solid #F5C400",
            paddingBottom: 12,
            marginBottom: 32,
          }}
        >
          12-Week Roadmap
        </h2>

        {MONTHS.map((month) => (
          <div key={month.num} style={{ marginBottom: 40 }}>
            {/* Month header */}
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 16,
                marginBottom: 20,
                padding: "16px 20px",
                background: "#F5C400",
                color: "#000",
              }}
            >
              <span style={{ fontSize: 36, fontWeight: 900, opacity: 0.25 }}>
                {month.num}
              </span>
              <div>
                <p style={{ fontWeight: 900, fontSize: 18, textTransform: "uppercase" }}>
                  Month {month.num} — {month.title}
                </p>
                <p style={{ fontWeight: 700, fontSize: 13 }}>
                  Base Stipend: {month.stipend}
                </p>
              </div>
            </div>

            {/* Weeks grid */}
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(200px, 1fr))", gap: 12 }}>
              {month.weeks.map((w) => (
                <div
                  key={w.week}
                  style={{
                    padding: "16px",
                    background: "#FFFFFF",
                    border: "2px solid #000",
                  }}
                >
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
                    <span
                      style={{
                        background: "#F5C400",
                        color: "#000",
                        fontWeight: 900,
                        fontSize: 11,
                        padding: "3px 8px",
                        textTransform: "uppercase",
                      }}
                    >
                      Week {w.week}
                    </span>
                    <span style={{ fontSize: 11, fontWeight: 700, color: "#F5C400" }}>
                      🎯 {w.target}
                    </span>
                  </div>
                  <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
                    {w.milestones.map((m, i) => (
                      <li
                        key={i}
                        style={{
                          fontSize: 12,
                          color: "#444",
                          paddingBottom: 6,
                          paddingLeft: 12,
                          position: "relative",
                          lineHeight: 1.5,
                        }}
                      >
                        <span style={{ position: "absolute", left: 0, color: "#F5C400", fontWeight: 900 }}>→</span>
                        {m}
                      </li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          </div>
        ))}
      </section>

      {/* ── RESPONSIBILITIES ── */}
      <section style={{ maxWidth: 900, margin: "0 auto", padding: "20px 24px 40px" }}>
        <h2
          style={{
            fontSize: 22,
            fontWeight: 900,
            textTransform: "uppercase",
            borderBottom: "3px solid #F5C400",
            paddingBottom: 12,
            marginBottom: 24,
          }}
        >
          Your Responsibilities
        </h2>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(260px, 1fr))", gap: 16 }}>
          {RESPONSIBILITIES.map((r) => (
            <div
              key={r.title}
              style={{
                padding: "20px",
                background: "#FFFFFF",
                border: "2px solid #000",
              }}
            >
              <span style={{ fontSize: 24, display: "block", marginBottom: 10 }}>{r.icon}</span>
              <p style={{ fontWeight: 800, fontSize: 13, textTransform: "uppercase", color: "#000", marginBottom: 10 }}>
                {r.title}
              </p>
              <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
                {r.points.map((p, i) => (
                  <li
                    key={i}
                    style={{
                      fontSize: 12,
                      color: "#444",
                      paddingBottom: 5,
                      paddingLeft: 12,
                      position: "relative",
                      lineHeight: 1.5,
                    }}
                  >
                    <span style={{ position: "absolute", left: 0, color: "#F5C400" }}>·</span>
                    {p}
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </section>

      {/* ── REPORTING ── */}
      <section style={{ maxWidth: 900, margin: "0 auto", padding: "20px 24px 40px" }}>
        <div
          style={{
            padding: "28px 32px",
            background: "#FFFFFF",
            border: "2px solid #000",
            display: "flex",
            gap: 32,
            flexWrap: "wrap",
          }}
        >
          <div style={{ flex: 1, minWidth: 220 }}>
            <h3 style={{ fontSize: 16, fontWeight: 900, textTransform: "uppercase", color: "#F5C400", marginBottom: 12 }}>
              Weekly Reporting
            </h3>
            {["Students added", "Engagement level (active days)", "Resumes collected", "Events conducted", "Insights & improvements"].map((item) => (
              <div key={item} style={{ display: "flex", gap: 10, alignItems: "flex-start", marginBottom: 8 }}>
                <span style={{ color: "#F5C400", fontWeight: 900, fontSize: 12, flexShrink: 0 }}>✓</span>
                <span style={{ fontSize: 13, color: "#555" }}>{item}</span>
              </div>
            ))}
          </div>
          <div style={{ flex: 1, minWidth: 220 }}>
            <h3 style={{ fontSize: 16, fontWeight: 900, textTransform: "uppercase", color: "#F5C400", marginBottom: 12 }}>
              Final Report (Week 12)
            </h3>
            {["Total students onboarded", "Total resumes collected", "Events / hackathons conducted", "Placements / internships driven", "Community health score"].map((item) => (
              <div key={item} style={{ display: "flex", gap: 10, alignItems: "flex-start", marginBottom: 8 }}>
                <span style={{ color: "#F5C400", fontWeight: 900, fontSize: 12, flexShrink: 0 }}>✓</span>
                <span style={{ fontSize: 13, color: "#555" }}>{item}</span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── CTA ── */}
      <section style={{ maxWidth: 900, margin: "0 auto", padding: "20px 24px 60px", textAlign: "center" }}>
        <div
          style={{
            padding: "48px 32px",
            background: "#F5C400",
            border: "3px solid #000",
            boxShadow: "8px 8px 0 #000",
          }}
        >
          <h2 style={{ fontSize: 28, fontWeight: 900, textTransform: "uppercase", color: "#000", marginBottom: 12 }}>
            Ready to Build Something Real?
          </h2>
          <p style={{ fontSize: 15, color: "#222", maxWidth: 500, margin: "0 auto 32px", lineHeight: 1.7 }}>
            This isn't a passive internship. You build. You lead. You earn.
            Fill out the form below and we'll get back to you within 24 hours.
          </p>

          {/* Primary CTA — Form */}
          <a
            href="https://jumbled-otter-c02.notion.site/c1534f8752fb4bdc98c6613c7cca2d30?pvs=105"
            target="_blank"
            rel="noopener noreferrer"
            style={{
              display: "inline-block",
              padding: "16px 40px",
              background: "#000",
              color: "#F5C400",
              fontWeight: 900,
              fontSize: 15,
              textTransform: "uppercase",
              letterSpacing: "0.1em",
              textDecoration: "none",
              border: "3px solid #000",
              boxShadow: "5px 5px 0 #333",
              marginBottom: 24,
            }}
          >
            Apply Now → Fill the Form
          </a>

          {/* Divider */}
          <p style={{ fontSize: 11, fontWeight: 800, textTransform: "uppercase", color: "#555", marginBottom: 16, letterSpacing: "0.1em" }}>
            — or reach out directly —
          </p>

          {/* Secondary CTA — Email */}
          <a
            href="mailto:mamlesh@upstrides.in?subject=Founder's Office Intern Application"
            style={{
              display: "inline-block",
              padding: "12px 28px",
              background: "transparent",
              color: "#000",
              fontWeight: 800,
              fontSize: 13,
              textTransform: "uppercase",
              letterSpacing: "0.08em",
              textDecoration: "none",
              border: "2px solid #000",
            }}
          >
            mamlesh@upstrides.in
          </a>
        </div>
      </section>
    </div>
  );
}
