import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { useEffect, useState, type ReactNode } from "react";
import { ResumeProvider, useResume } from "./context/ResumeContext";
import { AuthProvider, useAuth } from "./context/AuthContext";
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
import LinkedInReviewPage from "./pages/LinkedInReviewPage";
import LoginPage from "./pages/LoginPage";
import AdminPage from "./pages/AdminPage";
import FounderInternPage from "./pages/FounderInternPage";
import LeaderboardPage from "./pages/LeaderboardPage";
import "./index.css";

function AuthGuard({ children }: { children: ReactNode }) {
  const { user, isLoading } = useAuth();
  if (isLoading) return (
    <div className="flex items-center justify-center min-h-screen" style={{ background: "#0A0A0A" }}>
      <div className="text-xs font-black uppercase tracking-widest" style={{ color: "#F5C400" }}>
        Loading...
      </div>
    </div>
  );
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

function AppRoutes() {
  const { fileId, resumeData, templateChoice, enhancedData, reviewedSections } = useResume();

  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/" element={<AuthGuard><HomePage /></AuthGuard>} />
      <Route path="/upload" element={<AuthGuard><UploadPage /></AuthGuard>} />
      <Route
        path="/verify"
        element={
          <AuthGuard>
            <StepGuard condition={!!fileId} redirectTo="/">
              <VerifyPage />
            </StepGuard>
          </AuthGuard>
        }
      />
      <Route
        path="/processing"
        element={
          <AuthGuard>
            <StepGuard condition={!!resumeData && !!templateChoice} redirectTo="/">
              <ProcessingPage />
            </StepGuard>
          </AuthGuard>
        }
      />
      <Route
        path="/review"
        element={
          <AuthGuard>
            <StepGuard condition={!!enhancedData} redirectTo="/">
              <ReviewPage />
            </StepGuard>
          </AuthGuard>
        }
      />
      <Route
        path="/templates"
        element={
          <AuthGuard>
            <StepGuard condition={!!resumeData} redirectTo="/">
              <TemplatePage />
            </StepGuard>
          </AuthGuard>
        }
      />
      <Route
        path="/editor"
        element={
          <AuthGuard>
            <StepGuard condition={reviewedSections.length > 0} redirectTo="/">
              <EditorPage />
            </StepGuard>
          </AuthGuard>
        }
      />
      <Route path="/results" element={<AuthGuard><ResultsPage /></AuthGuard>} />
      <Route
        path="/download"
        element={
          <AuthGuard>
            <StepGuard condition={reviewedSections.length > 0} redirectTo="/">
              <DownloadPage />
            </StepGuard>
          </AuthGuard>
        }
      />
      <Route path="/linkedin-review" element={<AuthGuard><LinkedInReviewPage /></AuthGuard>} />
      <Route path="/admin" element={<AuthGuard><AdminPage /></AuthGuard>} />
      <Route path="/founder-intern" element={<FounderInternPage />} />
      <Route path="/leaderboard" element={<AuthGuard><LeaderboardPage /></AuthGuard>} />
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}

function AppContent() {
  const [backendReady, setBackendReady] = useState<boolean | null>(null);
  const { isLoading } = useAuth();

  useEffect(() => {
    const checkBackend = async () => {
      const isHealthy = await checkHealth();
      setBackendReady(isHealthy);
    };
    checkBackend();
    const interval = setInterval(checkBackend, 5000);
    return () => clearInterval(interval);
  }, []);

  if (isLoading) return null;

  return (
    <div className="flex flex-col min-h-screen">
      {backendReady === false && (
        <div style={{ background: "rgba(239,68,68,0.1)", borderBottom: "2px solid #ef4444" }} className="px-6 py-3">
          <div className="max-w-6xl mx-auto text-sm font-bold" style={{ color: "#ef4444" }}>
            Backend not responding — run:{" "}
            <code className="px-2 py-1 text-xs" style={{ background: "#200" }}>
              uvicorn app.main:app --reload --port 8001
            </code>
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
      <AuthProvider>
        <ResumeProvider>
          <BrowserRouter>
            <AppContent />
          </BrowserRouter>
        </ResumeProvider>
      </AuthProvider>
    </ErrorBoundary>
  );
}
