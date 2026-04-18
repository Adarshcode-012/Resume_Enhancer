export interface WeekDef {
  week: number;
  month: number;
  target: string;
  milestones: string[];
  baseWeekly: number; // ₹
}

export const INTERN_WEEKS: WeekDef[] = [
  { week: 1,  month: 1, target: "30 students",  baseWeekly: 750,  milestones: ["Create WhatsApp community group", "Add 30 students from your college", "Introduce Mamlesh & Upstride", "Start career conversations + goals", "Post 1 structured discussion"] },
  { week: 2,  month: 1, target: "50 students",  baseWeekly: 750,  milestones: ["Grow group to 50 students", "Daily engagement — questions, polls", "Post weekly event/webinar announcement", "Collect minimum 8 resumes", "Identify 2–3 active students"] },
  { week: 3,  month: 1, target: "80 students",  baseWeekly: 750,  milestones: ["Grow group to 80 students", "Start peer discussions", "Share real internship & project opportunities", "Collect 15+ resumes", "Shortlist top contributors"] },
  { week: 4,  month: 1, target: "100 students", baseWeekly: 750,  milestones: ["Grow group to 100 students", "Conduct one informal group session / Q&A", "Push resumes to 20+ total", "Identify potential leaders", "Submit first activity report"] },
  { week: 5,  month: 2, target: "130 students", baseWeekly: 1250, milestones: ["Expand group to 130 students", "Assign small roles to active members", "Start weekly themes (resume, projects, coding…)", "Introduce 'Student Spotlight'"] },
  { week: 6,  month: 2, target: "160 students", baseWeekly: 1250, milestones: ["Expand to 160 students", "Conduct 1 structured session (mock interview / resume review)", "Collect total 30+ resumes", "Start identifying hackathon participants"] },
  { week: 7,  month: 2, target: "200 students", baseWeekly: 1250, milestones: ["Expand to 200 students", "Plan an unofficial college hackathon", "Build team participation inside group", "Share learning resources actively"] },
  { week: 8,  month: 2, target: "240 students", baseWeekly: 1250, milestones: ["Expand to 240 students", "Execute mini-hackathon", "Identify winners & push for Upstride opportunities", "Submit performance report"] },
  { week: 9,  month: 3, target: "280 students", baseWeekly: 1750, milestones: ["Expand to 280 students", "Build structured community (separate topics/channels)", "Assign moderators from active students", "Start mentorship discussions"] },
  { week: 10, month: 3, target: "320 students", baseWeekly: 1750, milestones: ["Expand to 320 students", "Conduct second hackathon or major event", "Cross-college collaboration if possible", "Push 50+ total resumes"] },
  { week: 11, month: 3, target: "370 students", baseWeekly: 1750, milestones: ["Expand to 370 students", "Create strong engagement loops (daily activity)", "Identify top 10 performers from community", "Recommend candidates for internships"] },
  { week: 12, month: 3, target: "400+ students", baseWeekly: 1750, milestones: ["Expand to 400+ students", "Build a self-sustaining student ecosystem", "Final report: students, resumes, events, placements"] },
];

export const MONTH_PRIZES: Record<number, number[]> = {
  1: [500, 300, 200],
  2: [750, 500, 250],
  3: [1000, 700, 300],
};

export const MONTH_LABELS: Record<number, string> = {
  1: "Build the Base",
  2: "Engagement + Ownership",
  3: "Leadership + Impact",
};
