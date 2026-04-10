import { useState, useCallback, useMemo, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useResume, type SectionState } from "../context/ResumeContext";
import ColorPicker from "../components/ColorPicker";
import SectionReviewCard from "../components/SectionReviewCard";
import ATSPanel from "../components/ATSPanel";

export default function ReviewPage() {
  const navigate = useNavigate();
  const {
    resumeData,
    enhancedData,
    atsResult,
    setReviewedSections,
    setAccentColor,
  } = useResume();

  // ALL HOOKS MUST BE CALLED AT TOP LEVEL
  // Initialize sections state
  const [sections, setSections] = useState<SectionState[]>(() => {
    // Guard check: if data is missing, return empty array (we'll redirect below)
    if (!resumeData || !enhancedData) {
      return [];
    }

    const initialSections: SectionState[] = [];

    // Objective
    if (resumeData.objective) {
      initialSections.push({
        id: "objective",
        sectionName: "Objective",
        originalText: resumeData.objective,
        enhancedText: enhancedData.objective,
        currentText: enhancedData.objective,
        status: "needs_review",
      });
    }

    // Skills
    if (resumeData.skills.length > 0) {
      initialSections.push({
        id: "skills",
        sectionName: "Skills",
        originalText: resumeData.skills.join("\n"),
        enhancedText: enhancedData.skills_formatted,
        currentText: enhancedData.skills_formatted,
        status: "needs_review",
      });
    }

    // Experience
    resumeData.experience.forEach((exp, idx) => {
      const originalExp = `${exp.company} - ${exp.role} (${exp.duration})\n${exp.description}`;
      const enhancedExp = enhancedData.experience[idx]
        ? `${enhancedData.experience[idx].company} - ${enhancedData.experience[idx].role} (${enhancedData.experience[idx].duration})\n${enhancedData.experience[idx].description}`
        : originalExp;
      initialSections.push({
        id: `experience-${idx}`,
        sectionName: `Experience: ${exp.company}`,
        originalText: originalExp,
        enhancedText: enhancedExp,
        currentText: enhancedExp,
        status: "needs_review",
      });
    });

    // Projects
    resumeData.projects.forEach((proj, idx) => {
      const originalProj = `${proj.title}\n${proj.description}\nTech: ${proj.tech_stack}`;
      const enhancedProj = enhancedData.projects[idx]
        ? `${enhancedData.projects[idx].title}\n${enhancedData.projects[idx].description}\nTech: ${enhancedData.projects[idx].tech_stack}`
        : originalProj;
      initialSections.push({
        id: `projects-${idx}`,
        sectionName: `Project: ${proj.title}`,
        originalText: originalProj,
        enhancedText: enhancedProj,
        currentText: enhancedProj,
        status: "needs_review",
      });
    });

    // Achievements
    if (resumeData.achievements.length > 0) {
      initialSections.push({
        id: "achievements",
        sectionName: "Achievements",
        originalText: resumeData.achievements.join("\n"),
        enhancedText: enhancedData.achievements.join("\n"),
        currentText: enhancedData.achievements.join("\n"),
        status: "needs_review",
      });
    }

    // Education
    if (resumeData.education.length > 0) {
      initialSections.push({
        id: "education",
        sectionName: "Education",
        originalText: resumeData.education
          .map((e) => `${e.institution} - ${e.degree} (${e.year_range})`)
          .join("\n"),
        enhancedText: resumeData.education
          .map((e) => `${e.institution} - ${e.degree} (${e.year_range})`)
          .join("\n"),
        currentText: resumeData.education
          .map((e) => `${e.institution} - ${e.degree} (${e.year_range})`)
          .join("\n"),
        status: "needs_review",
      });
    }

    // Certifications
    if (resumeData.certifications.length > 0) {
      initialSections.push({
        id: "certifications",
        sectionName: "Certifications",
        originalText: resumeData.certifications.join("\n"),
        enhancedText: resumeData.certifications.join("\n"),
        currentText: resumeData.certifications.join("\n"),
        status: "needs_review",
      });
    }

    return initialSections;
  });

  const [localAccentColor, setLocalAccentColor] = useState<string | null>(null);

  // Update section status
  const handleStatusChange = useCallback(
    (id: string, status: SectionState["status"]) => {
      setSections((prev) =>
        prev.map((s) => (s.id === id ? { ...s, status } : s))
      );
    },
    []
  );

  // Update section text
  const handleTextChange = useCallback((id: string, text: string) => {
    setSections((prev) =>
      prev.map((s) => (s.id === id ? { ...s, currentText: text } : s))
    );
  }, []);

  // Calculate review progress
  const reviewedCount = useMemo(
    () => sections.filter((s) => s.status !== "needs_review").length,
    [sections]
  );
  const totalCount = sections.length;
  const allReviewed = reviewedCount === totalCount && totalCount > 0;

  // Guard navigation: redirect if required data is missing
  useEffect(() => {
    if (!resumeData || !enhancedData) {
      navigate("/");
    }
  }, [resumeData, enhancedData, navigate]);

  const handleGenerate = () => {
    setReviewedSections(sections);
    if (localAccentColor) {
      setAccentColor(localAccentColor);
    }
    navigate("/editor");
  };

  const handleColorChange = (color: string | null) => {
    if (color) {
      setLocalAccentColor(color);
      setAccentColor(color);
    }
  };

  const handleAcceptAll = useCallback(() => {
    setSections((prev) =>
      prev.map((s) => ({ ...s, status: "accepted" }))
    );
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 to-gray-950 px-6 py-12">
      <div className="max-w-7xl mx-auto space-y-8">
        {/* Header */}
        <div className="animate-fade-in-up">
          <p className="text-xs text-gray-400 uppercase tracking-wider mb-2">
            Step 5 of 7
          </p>
          <h1 className="text-4xl font-bold text-white mb-2">
            Review Your Resume
          </h1>
          <p className="text-gray-300">
            Accept the AI enhancements, edit content, or revert to the original.
            Choose your resume color.
          </p>
        </div>

        {/* Progress Badge and Accept All Button */}
        <div className="flex items-center gap-3">
          <div className="inline-block bg-blue-500 text-white px-4 py-2 rounded-lg font-semibold text-sm">
            {reviewedCount} of {totalCount} sections reviewed
          </div>
          <button
            onClick={handleAcceptAll}
            className="bg-green-600 text-white px-4 py-2 rounded-lg font-semibold text-sm hover:bg-green-700 transition"
          >
            Accept All
          </button>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Sections */}
            {sections.length === 0 ? (
              <div className="bg-gray-800 rounded-lg p-8 text-center">
                <p className="text-gray-300">No sections to review.</p>
              </div>
            ) : (
              sections.map((section) => (
                <SectionReviewCard
                  key={section.id}
                  section={section}
                  onStatusChange={handleStatusChange}
                  onTextChange={handleTextChange}
                  accentColor={localAccentColor}
                />
              ))
            )}

            {/* Generate Button */}
            <button
              onClick={handleGenerate}
              disabled={!allReviewed}
              className={`w-full py-3 rounded-lg font-semibold text-lg transition ${
                allReviewed
                  ? "bg-green-600 text-white hover:bg-green-700"
                  : "bg-gray-600 text-gray-400 cursor-not-allowed"
              }`}
            >
              {allReviewed
                ? "Generate My Resume ✓"
                : `Complete all ${totalCount} sections first`}
            </button>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Color Picker */}
            <ColorPicker
              selectedColor={localAccentColor}
              onColorChange={handleColorChange}
            />

            {/* ATS Panel */}
            {atsResult && <ATSPanel result={atsResult} />}

            {/* Info Card */}
            <div className="bg-blue-900 border border-blue-500 rounded-lg p-4">
              <h4 className="font-semibold text-blue-100 mb-2">💡 Tips</h4>
              <ul className="text-sm text-blue-200 space-y-2">
                <li>• Click "Edit" to modify any section</li>
                <li>• "Revert" restores the original text</li>
                <li>• All sections must be reviewed before generating</li>
                <li>• Choose an accent color for your resume</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
