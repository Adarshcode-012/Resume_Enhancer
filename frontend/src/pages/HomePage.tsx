import { Link } from "react-router-dom";

const features = [
  {
    icon: "🤖",
    title: "AI-Powered Enhancement",
    description:
      "Gemini AI rewrites your bullet points with strong action verbs and quantified results.",
  },
  {
    icon: "🎯",
    title: "ATS Keyword Matching",
    description:
      "Compare your resume against any job description and get an ATS compatibility score.",
  },
  {
    icon: "📄",
    title: "Multiple Formats",
    description:
      "Upload PDF or DOCX, download your enhanced resume in either format.",
  },
  {
    icon: "⚡",
    title: "Instant Results",
    description:
      "Get your polished resume in seconds — side-by-side comparison included.",
  },
];

const steps = [
  { num: "01", title: "Upload", description: "Drop your resume (PDF or DOCX)" },
  { num: "02", title: "Choose", description: "Select enhancement options" },
  { num: "03", title: "Enhance", description: "AI polishes your resume" },
  { num: "04", title: "Download", description: "Get your improved resume" },
];

export default function HomePage() {
  return (
    <div className="gradient-bg">
      {/* Hero */}
      <section className="max-w-5xl mx-auto px-6 pt-20 pb-16 text-center">
        <div className="animate-fade-in-up">
          <span className="inline-block px-4 py-1.5 rounded-full text-xs font-medium bg-accent/10 text-accent border border-accent/20 mb-6">
            Free AI Resume Enhancer
          </span>
          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold leading-tight mb-6">
            Polish Your Resume.
            <br />
            <span className="text-accent">Land Your Dream Job.</span>
          </h1>
          <p className="text-lg text-text-secondary max-w-2xl mx-auto mb-10">
            Upload your resume and let AI transform it into a job-winning
            document. Optimized for ATS systems and tailored to your target role.
          </p>
          <Link
            to="/upload"
            className="inline-flex items-center gap-2 px-8 py-3.5 rounded-xl gradient-primary text-white font-semibold text-lg hover:opacity-90 transition-opacity animate-pulse-glow"
          >
            Enhance My Resume
            <span>→</span>
          </Link>
        </div>
      </section>

      {/* Features */}
      <section className="max-w-5xl mx-auto px-6 py-16">
        <h2 className="text-2xl font-bold text-center mb-12">
          Everything You Need
        </h2>
        <div className="grid sm:grid-cols-2 gap-6">
          {features.map((f) => (
            <div
              key={f.title}
              className="rounded-xl border border-border bg-card p-6 hover:border-accent/30 transition-colors duration-300"
            >
              <span className="text-3xl mb-4 block">{f.icon}</span>
              <h3 className="text-lg font-semibold mb-2">{f.title}</h3>
              <p className="text-sm text-text-secondary">{f.description}</p>
            </div>
          ))}
        </div>
      </section>

      {/* How It Works */}
      <section className="max-w-5xl mx-auto px-6 py-16">
        <h2 className="text-2xl font-bold text-center mb-12">How It Works</h2>
        <div className="grid sm:grid-cols-4 gap-6">
          {steps.map((s) => (
            <div key={s.num} className="text-center">
              <div className="text-4xl font-bold text-accent/25 mb-2">
                {s.num}
              </div>
              <h3 className="font-semibold mb-1">{s.title}</h3>
              <p className="text-sm text-text-secondary">{s.description}</p>
            </div>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section className="max-w-3xl mx-auto px-6 py-16 text-center">
        <div className="rounded-2xl border border-border bg-card p-10">
          <h2 className="text-2xl font-bold mb-4">Ready to Stand Out?</h2>
          <p className="text-text-secondary mb-8">
            Join thousands of students who&apos;ve upgraded their resumes with
            PolishCV.
          </p>
          <Link
            to="/upload"
            className="inline-flex items-center gap-2 px-8 py-3 rounded-xl gradient-primary text-white font-semibold hover:opacity-90 transition-opacity"
          >
            Get Started — It&apos;s Free
          </Link>
        </div>
      </section>
    </div>
  );
}
