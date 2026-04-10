import { useState, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { useResume } from "../context/ResumeContext";
import UploadZone from "../components/UploadZone";
import JDInput from "../components/JDInput";
import type { UploadResponse } from "../types";

export default function UploadPage() {
  const navigate = useNavigate();
  const { setFileId, setFileType, setJobDescription } = useResume();
  const [uploadResult, setUploadResult] = useState<UploadResponse | null>(null);

  const handleUploadSuccess = useCallback(
    (response: UploadResponse) => {
      setUploadResult(response);
      setFileId(response.file_id);
      setFileType(response.file_type);
    },
    [setFileId, setFileType]
  );

  const canContinue = uploadResult !== null;

  const handleContinue = () => {
    if (!uploadResult) return;
    navigate("/verify");
  };

  const handleJDChange = (value: string) => {
    setJobDescription(value);
  };

  return (
    <div className="max-w-2xl mx-auto px-6 py-12">
      <div className="animate-fade-in-up space-y-8">
        {/* Step indicator */}
        <div>
          <p className="text-xs text-text-secondary uppercase tracking-wider mb-2">
            Step 1 of 6
          </p>
          <h1 className="text-3xl font-bold leading-tight mb-2">
            Upload your resume,
            <br />
            we'll do the rest.
          </h1>
          <p className="text-text-secondary text-sm">
            AI reads, rewrites, and formats your resume into a recruiter-ready
            document — in under a minute.
          </p>
        </div>

        {/* Upload zone */}
        <UploadZone onUploadSuccess={handleUploadSuccess} />

        {/* JD input */}
        <JDInput value="" onChange={handleJDChange} />

        {/* Continue button */}
        <div className="flex justify-end">
          <button
            disabled={!canContinue}
            onClick={handleContinue}
            className="
              px-6 py-3 rounded-lg font-medium text-sm
              border border-border
              transition-all duration-200
              disabled:opacity-30 disabled:cursor-not-allowed
              enabled:hover:border-accent enabled:hover:text-accent
              enabled:cursor-pointer
            "
          >
            Continue to verification →
          </button>
        </div>
      </div>
    </div>
  );
}

