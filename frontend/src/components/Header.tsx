import { Link, useLocation } from "react-router-dom";

const STEP_MAP: Record<string, number> = {
  "/": 1,
  "/upload": 1,
  "/verify": 2,
  "/templates": 3,
  "/processing": 4,
  "/review": 5,
  "/editor": 6,
  "/results": 7,
  "/download": 7,
};

const STEP_LABELS = ["Upload", "Verify", "Template", "Enhancing", "Review", "Editor", "Download"];

export default function Header() {
  const location = useLocation();
  const currentStep = STEP_MAP[location.pathname] ?? 1;

  const linkClass = (path: string) =>
    `text-sm transition-colors duration-200 ${
      location.pathname === path
        ? "text-accent font-semibold"
        : "text-text-secondary hover:text-text-primary"
    }`;

  // Only show step indicator if not on home page
  const showSteps = location.pathname !== "/" && currentStep > 1;

  return (
    <header className="glass sticky top-0 z-50">
      <div className="max-w-6xl mx-auto px-6 py-3.5 flex items-center justify-between">
        {/* Logo */}
        <Link to="/" className="flex items-center gap-1.5">
          <span className="text-lg font-bold text-text-primary">
            Polish<span className="text-accent">CV</span>
          </span>
        </Link>

        {/* Navigation */}
        <nav className="flex items-center gap-6">
          <Link to="/" className={linkClass("/")}>
            Home
          </Link>
          <Link to="/upload" className={linkClass("/upload")}>
            Enhance
          </Link>
          <Link
            to="/upload"
            className="px-4 py-2 rounded-lg gradient-primary text-white text-sm font-medium hover:opacity-90 transition-opacity"
          >
            Get Started
          </Link>
        </nav>
      </div>

      {/* Step Indicator */}
      {showSteps && (
        <div className="border-t border-border-light bg-gradient-to-r from-bg-light to-bg-primary">
          <div className="max-w-6xl mx-auto px-6 py-3">
            <div className="flex items-center justify-between gap-2">
              {STEP_LABELS.map((label, i) => {
                const stepNum = i + 1;
                const isDone = stepNum < currentStep;
                const isActive = stepNum === currentStep;

                return (
                  <div key={label} className="flex items-center flex-1">
                    {/* Step Pill */}
                    <div
                      className={`flex items-center justify-center w-8 h-8 rounded-full text-xs font-semibold transition-all ${
                        isDone
                          ? "bg-teal-100 text-teal-700"
                          : isActive
                          ? "bg-teal-600 text-white ring-2 ring-teal-400 ring-offset-2 ring-offset-bg-light"
                          : "bg-gray-200 text-gray-500"
                      }`}
                    >
                      {isDone ? "✓" : stepNum}
                    </div>

                    {/* Label */}
                    <span
                      className={`text-xs font-medium ml-2 ${
                        isDone
                          ? "text-teal-700"
                          : isActive
                          ? "text-teal-600 font-semibold"
                          : "text-gray-500"
                      }`}
                    >
                      {label}
                    </span>

                    {/* Line to next step */}
                    {i < STEP_LABELS.length - 1 && (
                      <div
                        className={`flex-1 h-1 mx-2 rounded-full transition-colors ${
                          isDone ? "bg-teal-200" : "bg-gray-200"
                        }`}
                      />
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </header>
  );
}
