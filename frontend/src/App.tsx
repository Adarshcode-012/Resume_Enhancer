import { BrowserRouter, Routes, Route } from "react-router-dom";
import { useEffect, useState } from "react";
import { ResumeProvider, useResume } from "./context/ResumeContext";
import { ErrorBoundary } from "./components/ErrorBoundary";
import { StepGuard } from "./components/StepGuard";
import { checkHealth } from "./services/api";
import Header from "./components/Header";
import Footer from "./components/Footer";
import HomePage from "./pages/HomePage";
import UploadPage from "./pages/UploadPage";
import VerifyPage from "./pages/VerifyPage";
import ProcessingPage from "./pages/ProcessingPage";
import ReviewPage from "./pages/ReviewPage";
import TemplatePage from "./pages/TemplatePage";
import ResultsPage from "./pages/ResultsPage";
import EditorPage from "./pages/EditorPage";
import DownloadPage from "./pages/DownloadPage";
import NotFoundPage from "./pages/NotFoundPage";
import "./index.css";

function AppRoutes() {
  const { fileId, resumeData, templateChoice, enhancedData, reviewedSections } = useResume();

  return (
    <Routes>
      <Route path="/" element={<HomePage />} />
      <Route path="/upload" element={<UploadPage />} />
      <Route
        path="/verify"
        element={
          <StepGuard condition={!!fileId} redirectTo="/">
            <VerifyPage />
          </StepGuard>
        }
      />
      <Route
        path="/processing"
        element={
          <StepGuard condition={!!resumeData && !!templateChoice} redirectTo="/">
            <ProcessingPage />
          </StepGuard>
        }
      />
      <Route
        path="/review"
        element={
          <StepGuard condition={!!enhancedData} redirectTo="/">
            <ReviewPage />
          </StepGuard>
        }
      />
      <Route
        path="/templates"
        element={
          <StepGuard condition={!!resumeData} redirectTo="/">
            <TemplatePage />
          </StepGuard>
        }
      />
      <Route
        path="/editor"
        element={
          <StepGuard condition={reviewedSections.length > 0} redirectTo="/">
            <EditorPage />
          </StepGuard>
        }
      />
      <Route path="/results" element={<ResultsPage />} />
      <Route
        path="/download"
        element={
          <StepGuard condition={reviewedSections.length > 0} redirectTo="/">
            <DownloadPage />
          </StepGuard>
        }
      />
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}

function AppContent() {
  const [backendReady, setBackendReady] = useState<boolean | null>(null);

  useEffect(() => {
    const checkBackend = async () => {
      const isHealthy = await checkHealth();
      setBackendReady(isHealthy);
    };

    checkBackend();
    // Check every 5 seconds if backend becomes available
    const interval = setInterval(checkBackend, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex flex-col min-h-screen">
      {/* Backend not available banner */}
      {backendReady === false && (
        <div className="bg-red-900/20 border-b border-red-500/20 px-6 py-3">
          <div className="max-w-6xl mx-auto text-sm text-red-400 flex items-center justify-between">
            <span>
              ⚠️ Backend server is not responding. Make sure to run:{" "}
              <code className="bg-red-900/40 px-2 py-1 rounded text-xs">
                uvicorn app.main:app --reload --port 8001
              </code>
            </span>
          </div>
        </div>
      )}

      <Header />
      <main className="flex-1">
        <AppRoutes />
      </main>
      <Footer />
    </div>
  );
}

export default function App() {
  return (
    <ErrorBoundary>
      <ResumeProvider>
        <BrowserRouter>
          <AppContent />
        </BrowserRouter>
      </ResumeProvider>
    </ErrorBoundary>
  );
}
