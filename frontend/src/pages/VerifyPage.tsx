import { useNavigate, Link } from "react-router-dom";
import { useEffect, useState, useCallback, useRef } from "react";
import { useResume } from "../context/ResumeContext";
import Spinner from "../components/Spinner";
import { extractResume } from "../services/api";
import type { ResumeData, ContactInfo } from "../types";

const DOMAIN_OPTIONS = ["general", "engineering", "business", "design"];

export default function VerifyPage() {
  const navigate = useNavigate();
  const { fileId, fileType, setResumeData } = useResume();

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [resumeDataLocal, setResumeDataLocal] = useState<ResumeData | null>(null);
  const extractedRef = useRef(false);

  const doExtract = useCallback(async () => {
    if (!fileId || !fileType) return;
    setLoading(true);
    setError("");
    try {
      const data = await extractResume({
        file_id: fileId,
        file_type: fileType,
      });
      setResumeDataLocal(data);
      setResumeData(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Extraction failed.");
    } finally {
      setLoading(false);
    }
  }, [fileId, fileType, setResumeData]);

  useEffect(() => {
    if (extractedRef.current) return;
    extractedRef.current = true;
    doExtract();
  }, [doExtract]);

  // --- No state guard ---
  if (!fileId) {
    return (
      <div className="max-w-3xl mx-auto px-6 py-20 text-center">
        <h1 className="text-2xl font-bold mb-4">No File Uploaded</h1>
        <p className="text-text-secondary mb-6">Upload a resume first.</p>
        <Link
          to="/upload"
          className="px-6 py-3 rounded-xl gradient-primary text-white font-semibold hover:opacity-90 transition-opacity inline-block"
        >
          Upload Resume
        </Link>
      </div>
    );
  }

  // --- Loading ---
  if (loading) {
    return (
      <div className="max-w-3xl mx-auto px-6 py-20 text-center">
        <Spinner size="lg" label="Extracting resume data..." />
      </div>
    );
  }

  // --- Error with retry ---
  if (error || !resumeDataLocal) {
    return (
      <div className="max-w-3xl mx-auto px-6 py-20 text-center">
        <div className="text-5xl mb-4">⚠️</div>
        <h1 className="text-2xl font-bold mb-2">Extraction Failed</h1>
        <p className="text-text-secondary mb-6">
          {error || "Something went wrong."}
        </p>
        <div className="flex justify-center gap-4">
          <button
            onClick={() => navigate("/upload")}
            className="px-5 py-2.5 rounded-lg gradient-primary text-white font-medium hover:opacity-90 transition-opacity"
          >
            ← Re-upload &amp; Try Again
          </button>
        </div>
      </div>
    );
  }

  // --- Helpers ---
  const updateContact = (field: keyof ContactInfo, value: string) => {
    setResumeDataLocal((prev) =>
      prev ? { ...prev, contact: { ...prev.contact, [field]: value } } : prev
    );
  };

  const updateField = (field: keyof ResumeData, value: string) => {
    setResumeDataLocal((prev) => (prev ? { ...prev, [field]: value } : prev));
  };

  const updateEducation = (index: number, field: string, value: string) => {
    setResumeDataLocal((prev) => {
      if (!prev) return prev;
      const education = [...prev.education];
      education[index] = { ...education[index], [field]: value };
      return { ...prev, education };
    });
  };

  const updateSkill = (index: number, value: string) => {
    setResumeDataLocal((prev) => {
      if (!prev) return prev;
      const skills = [...prev.skills];
      skills[index] = value;
      return { ...prev, skills };
    });
  };

  const removeSkill = (index: number) => {
    setResumeDataLocal((prev) => {
      if (!prev) return prev;
      const skills = prev.skills.filter((_, i) => i !== index);
      return { ...prev, skills };
    });
  };

  const addSkill = () => {
    setResumeDataLocal((prev) => {
      if (!prev) return prev;
      return { ...prev, skills: [...prev.skills, ""] };
    });
  };

  const updateProject = (index: number, field: string, value: string) => {
    setResumeDataLocal((prev) => {
      if (!prev) return prev;
      const projects = [...prev.projects];
      projects[index] = { ...projects[index], [field]: value };
      return { ...prev, projects };
    });
  };

  const updateExperience = (index: number, field: string, value: string) => {
    setResumeDataLocal((prev) => {
      if (!prev) return prev;
      const experience = [...prev.experience];
      experience[index] = { ...experience[index], [field]: value };
      return { ...prev, experience };
    });
  };

  const handleContinue = () => {
    if (!resumeDataLocal) return;
    setResumeData(resumeDataLocal);
    navigate("/processing");
  };

  return (
    <div className="max-w-3xl mx-auto px-6 py-12">
      <div className="animate-fade-in-up space-y-6">
        {/* Header */}
        <div>
          <p className="text-xs text-text-secondary uppercase tracking-wider mb-1">
            Step 2 of 6 · Checkpoint 1
          </p>
          <h1 className="text-3xl font-bold mb-1">
            Did we read your resume correctly?
          </h1>
          <p className="text-text-secondary text-sm">
            Click any field to edit before we send it to AI.
          </p>
        </div>

        {/* Contact info — editable grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <EditableCard
            label="Full Name"
            value={resumeDataLocal.contact.full_name}
            onChange={(v) => updateContact("full_name", v)}
          />
          <EditableCard
            label="Email"
            value={resumeDataLocal.contact.email}
            onChange={(v) => updateContact("email", v)}
          />
          <EditableCard
            label="Phone"
            value={resumeDataLocal.contact.phone}
            onChange={(v) => updateContact("phone", v)}
          />
          <EditableCard
            label="LinkedIn / GitHub"
            value={
              resumeDataLocal.contact.linkedin ||
              resumeDataLocal.contact.github
            }
            onChange={(v) => updateContact("linkedin", v)}
          />
        </div>

        {/* Objective */}
        <EditableTextArea
          label="Career Objective"
          value={resumeDataLocal.objective}
          onChange={(v) => updateField("objective", v)}
        />

        {/* Education & Skills side-by-side */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="rounded-xl border border-border bg-card p-4 space-y-3">
            <h3 className="text-xs text-text-secondary uppercase tracking-wider">Education</h3>
            <div className="space-y-3">
              {resumeDataLocal.education.map((e, i) => (
                <div key={i} className="space-y-1.5 pb-3 border-b border-border last:border-b-0 last:pb-0">
                  <input
                    type="text"
                    value={e.degree || ""}
                    onChange={(ev) => updateEducation(i, "degree", ev.target.value)}
                    placeholder="Degree"
                    className="w-full bg-transparent text-sm text-text-primary font-medium focus:outline-none border-b border-transparent focus:border-accent/40 pb-0.5 transition-colors"
                  />
                  <input
                    type="text"
                    value={e.institution || ""}
                    onChange={(ev) => updateEducation(i, "institution", ev.target.value)}
                    placeholder="Institution"
                    className="w-full bg-transparent text-xs text-text-secondary focus:outline-none border-b border-transparent focus:border-accent/40 pb-0.5 transition-colors"
                  />
                  <input
                    type="text"
                    value={e.year_range || ""}
                    onChange={(ev) => updateEducation(i, "year_range", ev.target.value)}
                    placeholder="Year Range"
                    className="w-full bg-transparent text-xs text-text-secondary focus:outline-none border-b border-transparent focus:border-accent/40 pb-0.5 transition-colors"
                  />
                  <input
                    type="text"
                    value={e.cgpa_or_percentage || ""}
                    onChange={(ev) => updateEducation(i, "cgpa_or_percentage", ev.target.value)}
                    placeholder="CGPA / Percentage"
                    className="w-full bg-transparent text-xs text-text-secondary focus:outline-none border-b border-transparent focus:border-accent/40 pb-0.5 transition-colors"
                  />
                </div>
              ))}
            </div>
          </div>
          <div className="rounded-xl border border-border bg-card p-4 space-y-3">
            <h3 className="text-xs text-text-secondary uppercase tracking-wider">Technical Skills</h3>
            <div className="space-y-2">
              {resumeDataLocal.skills.map((s, i) => (
                <div key={i} className="flex items-center gap-2">
                  <input
                    type="text"
                    value={s}
                    onChange={(ev) => updateSkill(i, ev.target.value)}
                    placeholder="Skill"
                    className="flex-1 bg-transparent text-xs text-text-primary focus:outline-none border-b border-transparent focus:border-accent/40 pb-0.5 transition-colors"
                  />
                  <button
                    onClick={() => removeSkill(i)}
                    className="p-1 text-text-secondary hover:text-red-400 transition-colors"
                    title="Remove skill"
                  >
                    ✕
                  </button>
                </div>
              ))}
              {resumeDataLocal.skills.length === 0 && (
                <p className="text-xs text-text-secondary italic">No skills detected</p>
              )}
              <button
                onClick={addSkill}
                className="mt-2 text-xs text-accent hover:opacity-75 transition-opacity font-medium"
              >
                + Add Skill
              </button>
            </div>
          </div>
        </div>

        {/* Projects */}
        {resumeDataLocal.projects.length > 0 && (
          <div className="rounded-xl border border-border bg-card p-4 space-y-3">
            <h3 className="text-xs text-text-secondary uppercase tracking-wider">Projects Detected</h3>
            <div className="space-y-3">
              {resumeDataLocal.projects.map((p, i) => (
                <div key={i} className="space-y-1.5 pb-3 border-b border-border last:border-b-0 last:pb-0">
                  <input
                    type="text"
                    value={p.title || ""}
                    onChange={(ev) => updateProject(i, "title", ev.target.value)}
                    placeholder="Project Title"
                    className="w-full bg-transparent text-sm text-text-primary font-medium focus:outline-none border-b border-transparent focus:border-accent/40 pb-0.5 transition-colors"
                  />
                  <input
                    type="text"
                    value={p.tech_stack || ""}
                    onChange={(ev) => updateProject(i, "tech_stack", ev.target.value)}
                    placeholder="Technologies"
                    className="w-full bg-transparent text-xs text-text-secondary focus:outline-none border-b border-transparent focus:border-accent/40 pb-0.5 transition-colors"
                  />
                  <textarea
                    value={p.description || ""}
                    onChange={(ev) => updateProject(i, "description", ev.target.value)}
                    placeholder="Project Description"
                    rows={2}
                    className="w-full bg-transparent text-xs text-text-secondary focus:outline-none border-b border-transparent focus:border-accent/40 pb-0.5 transition-colors resize-none"
                  />
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Experience */}
        {resumeDataLocal.experience.length > 0 && (
          <div className="rounded-xl border border-border bg-card p-4 space-y-3">
            <h3 className="text-xs text-text-secondary uppercase tracking-wider">Work Experience</h3>
            <div className="space-y-3">
              {resumeDataLocal.experience.map((e, i) => (
                <div key={i} className="space-y-1.5 pb-3 border-b border-border last:border-b-0 last:pb-0">
                  <input
                    type="text"
                    value={e.role || ""}
                    onChange={(ev) => updateExperience(i, "role", ev.target.value)}
                    placeholder="Job Title"
                    className="w-full bg-transparent text-sm text-text-primary font-medium focus:outline-none border-b border-transparent focus:border-accent/40 pb-0.5 transition-colors"
                  />
                  <input
                    type="text"
                    value={e.company || ""}
                    onChange={(ev) => updateExperience(i, "company", ev.target.value)}
                    placeholder="Company"
                    className="w-full bg-transparent text-xs text-text-secondary focus:outline-none border-b border-transparent focus:border-accent/40 pb-0.5 transition-colors"
                  />
                  <input
                    type="text"
                    value={e.duration || ""}
                    onChange={(ev) => updateExperience(i, "duration", ev.target.value)}
                    placeholder="Duration"
                    className="w-full bg-transparent text-xs text-text-secondary focus:outline-none border-b border-transparent focus:border-accent/40 pb-0.5 transition-colors"
                  />
                  <textarea
                    value={e.description || ""}
                    onChange={(ev) => updateExperience(i, "description", ev.target.value)}
                    placeholder="Description / Achievements"
                    rows={2}
                    className="w-full bg-transparent text-xs text-text-secondary focus:outline-none border-b border-transparent focus:border-accent/40 pb-0.5 transition-colors resize-none"
                  />
                  <input
                    type="text"
                    value={e.tech_stack || ""}
                    onChange={(ev) => updateExperience(i, "tech_stack", ev.target.value)}
                    placeholder="Technologies Used"
                    className="w-full bg-transparent text-xs text-text-secondary focus:outline-none border-b border-transparent focus:border-accent/40 pb-0.5 transition-colors"
                  />
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Domain selector */}
        <div className="rounded-xl border border-border bg-card p-4">
          <label className="text-xs text-text-secondary uppercase tracking-wider mb-2 block">
            Detected Domain
          </label>
          <select
            value={resumeDataLocal.domain}
            onChange={(e) => updateField("domain", e.target.value)}
            className="bg-bg-dark border border-border rounded-lg px-3 py-2 text-sm focus:border-accent/50 focus:outline-none transition-colors w-full sm:w-auto"
          >
            {DOMAIN_OPTIONS.map((d) => (
              <option key={d} value={d}>
                {d.charAt(0).toUpperCase() + d.slice(1)}
              </option>
            ))}
          </select>
        </div>

        {/* Missing sections warning */}
        {resumeDataLocal.missing_sections.length > 0 && (
          <div className="rounded-xl border border-amber-500/30 bg-amber-500/5 p-5">
            <h3 className="font-semibold text-amber-400 text-sm mb-2">
              ⚠ Suggestion
            </h3>
            <p className="text-sm text-text-secondary">
              {resumeDataLocal.missing_sections.length === 1
                ? `No ${resumeDataLocal.missing_sections[0].toLowerCase()} detected.`
                : `The following sections appear empty: ${resumeDataLocal.missing_sections.join(", ")}.`}
              {" "}Consider adding{" "}
              {resumeDataLocal.missing_sections.length === 1 ? "it" : "them"} —
              even brief entries strengthen your application.
            </p>
          </div>
        )}

        {/* Actions */}
        <div className="flex justify-between pt-2">
          <button
            onClick={() => navigate("/upload")}
            className="px-5 py-2.5 rounded-lg border border-border hover:border-accent/50 transition-colors font-medium text-sm"
          >
            ← Back
          </button>
          <button
            onClick={handleContinue}
            className="px-6 py-2.5 rounded-lg border border-border hover:border-accent hover:text-accent transition-all font-medium text-sm"
          >
            Looks good — start enhancing →
          </button>
        </div>
      </div>
    </div>
  );
}

/* ===== Sub-components ===== */

function EditableCard({
  label,
  value,
  onChange,
}: {
  label: string
  value: string
  onChange: (v: string) => void
}) {
  return (
    <div className="rounded-xl border border-border bg-card p-4 space-y-1.5">
      <label className="text-xs text-text-secondary uppercase tracking-wider">
        {label}
      </label>
      <input
        type="text"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="w-full bg-transparent text-text-primary font-medium focus:outline-none border-b border-transparent focus:border-accent/40 pb-0.5 transition-colors"
        placeholder={`Enter ${label.toLowerCase()}`}
      />
    </div>
  );
}

function EditableTextArea({
  label,
  value,
  onChange,
}: {
  label: string
  value: string
  onChange: (v: string) => void
}) {
  return (
    <div className="rounded-xl border border-border bg-card p-4 space-y-1.5">
      <label className="text-xs text-text-secondary uppercase tracking-wider">
        {label}
      </label>
      <textarea
        value={value}
        onChange={(e) => onChange(e.target.value)}
        rows={3}
        className="w-full bg-transparent text-text-primary text-sm leading-relaxed focus:outline-none resize-none border-b border-transparent focus:border-accent/40 pb-0.5 transition-colors"
        placeholder={`Enter ${label.toLowerCase()}`}
      />
    </div>
  );
}
