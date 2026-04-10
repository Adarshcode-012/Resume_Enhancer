import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useResume } from "../context/ResumeContext";
import Spinner from "../components/Spinner";
import type { GeneratedResume } from "../types";

export default function ResultsPage() {
  const navigate = useNavigate();
  const {
    resumeData,
    reviewedSections,
    enhancedData,
    templateChoice,
    accentColor,
    setGeneratedIds,
  } = useResume();

  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const generateResume = async () => {
      if (!resumeData || !enhancedData || reviewedSections.length === 0) {
        console.error(
          "ResultsPage - Missing required data:",
          {resumeData, enhancedData, reviewedSections}
        );
        setError("Missing resume data. Please start over.");
        return;
      }

      try {
        const apiUrl = import.meta.env.VITE_API_URL || "";
        console.log("ResultsPage - Using API URL:", apiUrl);

        // Build FinalResumeData from enhanced response
        const finalData = {
          contact: {
            full_name: resumeData.contact.full_name || "",
            email: resumeData.contact.email || "",
            phone: resumeData.contact.phone || "",
            linkedin_url: resumeData.contact.linkedin || "",
            github_url: resumeData.contact.github || "",
          },
          objective: enhancedData.objective,
          education: (resumeData.education || []).map((edu) => ({
            degree: edu.degree || "",
            school: edu.institution || "",
            year: edu.year_range || "",
          })),
          skills: enhancedData.skills_formatted,
          projects: (enhancedData.projects || []).map((proj) => ({
            name: proj.title || "",
            technologies: proj.tech_stack || "",
            description: proj.description || "",
          })),
          experience: (enhancedData.experience || []).map((exp) => ({
            job_title: exp.role || "",
            company: exp.company || "",
            dates: exp.duration || "",
            bullets: typeof exp.description === "string" 
              ? [exp.description]
              : Array.isArray(exp.description)
              ? exp.description
              : [],
          })),
          certifications: resumeData.certifications || [],
          achievements: enhancedData.achievements || [],
          accent_color: accentColor || "#1D9E75",
          template_choice: templateChoice,
        };

        console.log(
          "ResultsPage - Calling /api/generate with data:",
          finalData
        );

        // Call /api/generate
        const response = await fetch(`${apiUrl}/api/generate`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(finalData),
        });

        console.log("ResultsPage - Generate response status:", response.status);

        if (!response.ok) {
          const errorData = await response.json();
          console.error("ResultsPage - Generation error:", errorData);
          
          // Handle error message - might be string, array, or object
          let errorMessage = "Generation failed";
          if (typeof errorData?.detail === "string") {
            errorMessage = errorData.detail;
          } else if (typeof errorData?.detail === "object") {
            errorMessage = JSON.stringify(errorData.detail);
          } else if (typeof errorData?.message === "string") {
            errorMessage = errorData.message;
          }
          
          throw new Error(errorMessage);
        }

        const result: GeneratedResume = await response.json();
        console.log("ResultsPage - Generation succeeded:", result);

        // Store in context
        setGeneratedIds({
          docxId: result.docx_id,
          pdfId: result.pdf_id,
          pdfAvailable: result.pdf_available,
        });

        // Navigate to download page
        navigate("/download");
      } catch (err) {
        const message =
          err instanceof Error ? err.message : "Generation failed";
        console.error("ResultsPage - Catch error:", message, err);
        setError(message);
      }
    };

    generateResume();
  }, [resumeData, enhancedData, reviewedSections, templateChoice, accentColor, navigate, setGeneratedIds]);

  if (error) {
    return (
      <main className="max-w-2xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-12">
        <div className="p-8 bg-red-50 border border-red-200 rounded-lg text-center">
          <h2 className="text-2xl font-bold text-red-900 mb-4">
            Generation Failed
          </h2>
          <p className="text-red-700 mb-6">{error}</p>
          <button
            onClick={() => navigate("/templates")}
            className="px-6 py-3 bg-red-600 text-white rounded-lg font-semibold hover:bg-red-700"
          >
            Back to Templates
          </button>
        </div>
      </main>
    );
  }

  return (
    <div className="flex items-center justify-center min-h-screen bg-gray-50">
      <div className="flex-1 flex flex-col items-center justify-center">
        <div className="text-center">
          <Spinner />
          <h2 className="text-2xl font-bold text-gray-900 mt-6 mb-2">
            Generating Your Resume
          </h2>
          <p className="text-gray-600">
            Formatting your resume with the selected template...
          </p>
        </div>
      </div>
    </div>
    );
  }
