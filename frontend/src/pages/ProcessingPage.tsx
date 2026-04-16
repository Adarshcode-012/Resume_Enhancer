import { useNavigate } from "react-router-dom";
import { useEffect, useState, useCallback, useRef } from "react";
import { useResume } from "../context/ResumeContext";
import { enhanceResume, checkHealth } from "../services/api";
import axios from "axios";

const STEPS = [
  "Parsing resume structure",
  "Extracting all sections",
  "Rewriting with AI",
  "ATS keyword matching",
  "Populating template",
  "Final quality check",
];

const STEP_DELAY = 1200; // ms per step

export default function ProcessingPage() {
  const navigate = useNavigate();
  const { resumeData, setEnhancedData, setTokenUsage } = useResume();

  const [activeStep, setActiveStep] = useState(0);
  const [animationDone, setAnimationDone] = useState(false);
  const [apiDone, setApiDone] = useState(false);
  const [error, setError] = useState("");
  const [isSlowConnection, setIsSlowConnection] = useState(false);
  const calledRef = useRef(false);
  const slowTimeoutRef = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);

  // --- API call (once) ---
  const doEnhance = useCallback(async () => {
    console.log("[ProcessingPage] doEnhance called. resumeData =", resumeData ? "present" : "NULL");
    
    if (!resumeData) {
      console.error("[ProcessingPage] ERROR: resumeData is null - cannot proceed");
      setError("Resume data was lost. Please start over.");
      setApiDone(true);
      return;
    }

    setError("");
    setApiDone(false);
    setIsSlowConnection(false);

    console.log("[ProcessingPage] Checking if backend is reachable...");

    // Verify backend is running
    try {
      const isHealthy = await checkHealth();
      if (!isHealthy) {
        console.error("[ProcessingPage] Backend health check FAILED");
        setError("Cannot connect to backend. Is it running on localhost:8001?");
        setApiDone(true);
        return;
      }
      console.log("[ProcessingPage] Backend health check PASSED");
    } catch (healthErr) {
      console.error("[ProcessingPage] Health check error:", healthErr);
      setError("Cannot reach backend. Make sure it's running on localhost:8001");
      setApiDone(true);
      return;
    }

    console.log("[ProcessingPage] Starting enhancement API call to backend...");

    // Show slow connection warning after 30 seconds
    slowTimeoutRef.current = setTimeout(() => {
      console.warn("[ProcessingPage] Slow connection detected after 30s");
      setIsSlowConnection(true);
    }, 30000);

    try {
      // Create cancellable request with extended timeout for enhancement
      const cancelSource = axios.CancelToken.source();
      const enhanceTimeout = setTimeout(() => {
        console.warn("[ProcessingPage] Timeout after 5 minutes - cancelling request");
        cancelSource.cancel("Enhancement request timeout");
      }, 300000); // 5 minute timeout

      console.log("[ProcessingPage] Calling enhanceResume with:", { 
        domain: resumeData.domain,
        resumeDataKeys: Object.keys(resumeData)
      });

      const result = await enhanceResume({
        resume_data: resumeData,
        domain: resumeData.domain,
      });

      console.log("[ProcessingPage] API SUCCESS - response received");
      clearTimeout(enhanceTimeout);
      setEnhancedData(result.enhanced);
      if (result.token_usage) {
        setTokenUsage(result.token_usage);
      }
      setIsSlowConnection(false);
      return result;
    } catch (err) {
      const message =
        err instanceof Error ? err.message : "Enhancement failed.";
      console.error("[ProcessingPage] API ERROR:", { message, fullError: err });
      setError(message);
      setIsSlowConnection(false);
      return null;
    } finally {
      if (slowTimeoutRef.current) clearTimeout(slowTimeoutRef.current);
      console.log("[ProcessingPage] Setting apiDone=true, triggering auto-navigate if ready");
      setApiDone(true);
    }
  }, [resumeData, setEnhancedData]);

  useEffect(() => {
    if (calledRef.current) return;
    calledRef.current = true;
    doEnhance();
  }, [doEnhance]);

  // --- Step animation ---
  useEffect(() => {
    if (activeStep >= STEPS.length) {
      setAnimationDone(true);
      return;
    }
    const timer = setTimeout(() => setActiveStep((s) => s + 1), STEP_DELAY);
    return () => clearTimeout(timer);
  }, [activeStep]);

  // --- Auto-advance when both animation and API are done ---
  useEffect(() => {
    if (animationDone && apiDone && !error) {
      navigate("/review");
    }
  }, [animationDone, apiDone, error, navigate]);

  // --- No state ---
  if (!resumeData) {
    return (
      <div className="max-w-3xl mx-auto px-6 py-20 text-center">
        <h1 className="text-2xl font-bold mb-4">No Resume Data</h1>
        <p className="text-text-secondary mb-6">
          Please upload and verify a resume first.
        </p>
        <button
          onClick={() => navigate("/upload")}
          className="px-6 py-3 rounded-xl gradient-primary text-white font-semibold hover:opacity-90 transition-opacity"
        >
          Upload Resume
        </button>
      </div>
    );
  }

  // --- Error ---
  if (error && apiDone) {
    return (
      <div className="max-w-3xl mx-auto px-6 py-20 text-center animate-fade-in-up">
        <div className="text-5xl mb-4">⚠️</div>
        <h1 className="text-2xl font-bold mb-2">Enhancement Failed</h1>
        <p className="text-text-secondary mb-6">{error}</p>
        <div className="flex justify-center gap-4">
          <button
            onClick={() => navigate("/upload")}
            className="px-5 py-2.5 rounded-lg border border-border hover:border-accent/50 transition-colors font-medium"
          >
            ← Re-upload
          </button>
          <button
            onClick={() => {
              calledRef.current = false;
              setActiveStep(0);
              setAnimationDone(false);
              doEnhance();
            }}
            className="px-5 py-2.5 rounded-lg gradient-primary text-white font-medium hover:opacity-90 transition-opacity"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  // --- Processing animation ---
  return (
    <div className="max-w-xl mx-auto px-6 py-20 text-center animate-fade-in-up">
      <p className="text-xs text-text-secondary uppercase tracking-wider mb-6">
        Step 4 of 6
      </p>

      {/* Pulse ring */}
      <div className="relative w-16 h-16 mx-auto mb-8">
        <div className="absolute inset-0 rounded-full border-2 border-accent/30 animate-ping" />
        <div className="absolute inset-0 rounded-full border-2 border-accent flex items-center justify-center">
          <svg
            className="w-6 h-6 text-accent"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            strokeWidth={1.5}
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09zM18.259 8.715L18 9.75l-.259-1.035a3.375 3.375 0 00-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 002.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 002.455 2.456L21.75 6l-1.036.259a3.375 3.375 0 00-2.455 2.456z"
            />
          </svg>
        </div>
      </div>

      <h1 className="text-2xl font-bold mb-2">AI is enhancing your resume</h1>
      <p className="text-text-secondary text-sm mb-10">
        Rewriting bullet points, matching keywords, and polishing your story.
      </p>

      {/* Step list */}
      <div className="rounded-xl border border-border bg-card p-6 text-left space-y-4">
        {STEPS.map((step, i) => {
          const isDone = i < activeStep;
          const isActive = i === activeStep;
          return (
            <div
              key={step}
              className={`flex items-center gap-3 transition-all duration-300 ${
                isDone
                  ? "text-accent"
                  : isActive
                  ? "text-text-primary font-semibold"
                  : "text-text-secondary/40"
              }`}
            >
              {/* Indicator */}
              <div
                className={`w-2.5 h-2.5 rounded-full shrink-0 transition-all duration-300 ${
                  isDone
                    ? "bg-accent"
                    : isActive
                    ? "bg-accent animate-pulse"
                    : "bg-border"
                }`}
              />
              <span className="text-sm">{step}</span>
            </div>
          );
        })}
      </div>

      {/* Waiting message after animation completes but API still running */}
      {animationDone && !apiDone && (
        <>
          <p className="text-text-secondary text-sm mt-6 animate-pulse">
            Almost there...
          </p>
          {isSlowConnection && (
            <div className="mt-6 p-4 rounded-lg bg-accent/5 border border-accent/20">
              <p className="text-xs text-accent font-medium">
                ⏱️ This is taking longer than usual. Please wait while we finish processing your resume with AI.
              </p>
            </div>
          )}
        </>
      )}
    </div>
  );
}
