import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useResume } from "../context/ResumeContext";
import Spinner from "../components/Spinner";

export default function DownloadPage() {
  const navigate = useNavigate();
  const { editorSections, resetAll } = useResume();

  const [showNewButton, setShowNewButton] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => setShowNewButton(true), 300000);
    return () => clearTimeout(timer);
  }, []);

  useEffect(() => {
    if (editorSections.length === 0) {
      navigate("/", { replace: true });
    }
  }, [editorSections, navigate]);

  if (editorSections.length === 0) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-50">
        <Spinner />
      </div>
    );
  }

  const handleStartNew = () => {
    resetAll();
    navigate("/upload");
  };

  return (
    <main className="max-w-4xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-12">
      
      <div className="mb-8">
        <p className="text-xs text-gray-400 uppercase tracking-wider mb-2">
          Step 7 of 7 — Final
        </p>
      </div>

      <div className="text-center mb-12">
        <div className="mb-4 flex justify-center">
          <div className="w-16 h-16 bg-teal-100 rounded-full flex items-center justify-center">
            <svg
              className="w-8 h-8 text-teal-600"
              fill="currentColor"
              viewBox="0 0 20 20"
            >
              <path
                fillRule="evenodd"
                d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                clipRule="evenodd"
              />
            </svg>
          </div>
        </div>
        <h1 className="text-3xl font-bold text-gray-900 mb-3">
          Resume Created Successfully
        </h1>
        <p className="text-lg text-gray-600">
          Your resume has been created and is ready to download.
        </p>
      </div>

      <div className="mb-12 p-6 bg-blue-50 border border-blue-200 rounded-lg">
        <h3 className="font-semibold text-blue-900 mb-3">What's Next</h3>
        <ul className="text-sm text-blue-800 space-y-2">
          <li>Resume has been formatted with your selected template</li>
          <li>All sections are tailored for ATS compatibility</li>
          <li>Ready to download in PDF or DOCX format</li>
        </ul>
      </div>

      <div className="flex flex-col sm:flex-row gap-4 justify-center mb-12">
        <button
          onClick={() => navigate("/editor")}
          className="px-8 py-3 rounded-lg font-semibold bg-teal-600 text-white hover:bg-teal-700 transition-all shadow-md hover:shadow-lg"
        >
          Back to Editor
        </button>
        
        {showNewButton && (
          <button
            onClick={handleStartNew}
            className="px-8 py-3 rounded-lg font-semibold text-teal-600 border-2 border-teal-600 hover:bg-teal-50 transition-all"
          >
            Start a New Resume
          </button>
        )}
      </div>
    </main>
  );
}
