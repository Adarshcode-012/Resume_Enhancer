import { useCallback, useRef, useState } from "react";
import type { UploadResponse, UploadStatus } from "../types";
import { uploadResume } from "../services/api";

const MAX_SIZE_MB = 5;
const ALLOWED_EXTENSIONS = ["pdf", "docx"];

interface UploadZoneProps {
  onUploadSuccess: (response: UploadResponse) => void;
}

export default function UploadZone({ onUploadSuccess }: UploadZoneProps) {
  const [status, setStatus] = useState<UploadStatus>("idle");
  const [dragActive, setDragActive] = useState(false);
  const [error, setError] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadResult, setUploadResult] = useState<UploadResponse | null>(null);
  const [uploadProgress, setUploadProgress] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);

  /** Client-side validation before sending to server. */
  const validateFile = useCallback((file: File): string | null => {
    const ext = file.name.split(".").pop()?.toLowerCase();
    if (!ext || !ALLOWED_EXTENSIONS.includes(ext)) {
      return "Only PDF and DOCX files are supported.";
    }
    if (file.size > MAX_SIZE_MB * 1024 * 1024) {
      return `File too large. Maximum size is ${MAX_SIZE_MB} MB.`;
    }
    if (file.size === 0) {
      return "File is empty.";
    }
    // Note: MIME type check on client is lenient since server will validate bytes
    // Some systems may report incorrect MIME types
    return null;
  }, []);

  /** Handle a selected or dropped file. */
  const handleFile = useCallback(
    async (file: File) => {
      // Client-side validation first
      const validationError = validateFile(file);
      if (validationError) {
        setError(validationError);
        setStatus("error");
        setSelectedFile(null);
        setUploadResult(null);
        setUploadProgress(0);
        return;
      }

      setSelectedFile(file);
      setError("");
      setStatus("uploading");
      setUploadProgress(0);

      try {
        const result = await uploadResume(file, (progress) => {
          setUploadProgress(progress);
        });
        setUploadResult(result);
        setStatus("success");
        setUploadProgress(100);
        onUploadSuccess(result);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Upload failed.");
        setStatus("error");
        setUploadResult(null);
        setUploadProgress(0);
      }
    },
    [validateFile, onUploadSuccess]
  );

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDragActive(false);
      const file = e.dataTransfer.files[0];
      if (file) handleFile(file);
    },
    [handleFile]
  );

  const handleInputChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0];
      if (file) handleFile(file);
      // Reset input so the same file can be re-selected
      if (inputRef.current) inputRef.current.value = "";
    },
    [handleFile]
  );

  const formatSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  return (
    <div className="space-y-3">
      {/* Drop zone */}
      <div
        className={`
          relative rounded-xl border-2 border-dashed transition-all duration-300 cursor-pointer
          ${
            status === "success"
              ? "border-accent/60 bg-accent/5"
              : dragActive
                ? "border-accent bg-accent/10"
                : status === "error"
                  ? "border-red-500/40 bg-red-500/5"
                  : "border-border hover:border-accent/40 bg-card"
          }
        `}
        onDragOver={(e) => {
          e.preventDefault();
          setDragActive(true);
        }}
        onDragLeave={() => setDragActive(false)}
        onDrop={handleDrop}
        onClick={() => inputRef.current?.click()}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,.docx"
          className="hidden"
          onChange={handleInputChange}
        />

        <div className="flex flex-col items-center justify-center py-12 px-6">
          {/* Icon */}
          {status === "uploading" ? (
            <div className="w-10 h-10 border-2 border-border border-t-accent rounded-full animate-spin mb-4" />
          ) : status === "success" ? (
            <div className="w-10 h-10 rounded-full bg-accent/20 flex items-center justify-center mb-4">
              <svg className="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
              </svg>
            </div>
          ) : (
            <div className="w-10 h-10 rounded-full bg-accent/10 flex items-center justify-center mb-4">
              <svg className="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" />
              </svg>
            </div>
          )}

          {/* Text */}
          {status === "uploading" ? (
            <div className="w-full space-y-2">
              <p className="text-text-secondary text-sm">Uploading...</p>
              <div className="w-full bg-border rounded-full h-2 overflow-hidden">
                <div
                  className="bg-accent h-full transition-all duration-300 ease-out"
                  style={{ width: `${uploadProgress}%` }}
                />
              </div>
              <p className="text-xs text-text-secondary text-center">{uploadProgress}%</p>
            </div>
          ) : status === "success" && selectedFile && uploadResult ? (
            <div className="text-center space-y-1">
              <p className="font-medium text-accent">
                ✓ {uploadResult.original_name}
              </p>
              <p className="text-xs text-text-secondary">
                {formatSize(selectedFile.size)} · {uploadResult.file_type.toUpperCase()}
              </p>
              <p className="text-xs text-text-secondary mt-2">
                Click or drop to replace
              </p>
            </div>
          ) : (
            <div className="text-center space-y-1">
              <p className="font-medium text-text-primary">
                Drop your resume here
              </p>
              <p className="text-sm text-text-secondary">
                or click to browse
              </p>
              <p className="text-xs text-text-secondary mt-1">
                PDF · DOCX supported
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Error message */}
      {status === "error" && error && (
        <div className="flex flex-col gap-2 px-4 py-3 rounded-lg bg-red-500/10 border border-red-500/20 text-red-400 text-sm">
          <div className="flex items-start gap-2">
            <svg className="w-4 h-4 mt-0.5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v2m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <span>{error}</span>
          </div>
          {error.includes("Network") && (
            <div className="text-xs text-red-300/80 ml-6">
              Make sure the backend is running: <code className="bg-red-900/30 px-1 rounded">uvicorn app.main:app --reload --port 8001</code>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
