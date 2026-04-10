import type { ATSResult } from "../types";

interface ATSPanelProps {
  result: ATSResult | null;
  isLoading?: boolean;
}

function getScoreColor(score: number | null): string {
  if (score === null) return "text-gray-500";
  if (score < 50) return "text-red-600";
  if (score < 75) return "text-amber-600";
  return "text-teal-600";
}

function getProgressColor(score: number | null): string {
  if (score === null) return "bg-gray-300";
  if (score < 50) return "bg-red-600";
  if (score < 75) return "bg-amber-600";
  return "bg-teal-600";
}

function getScoreBgColor(score: number | null): string {
  if (score === null) return "bg-gray-50";
  if (score < 50) return "bg-red-50";
  if (score < 75) return "bg-amber-50";
  return "bg-teal-50";
}

export default function ATSPanel({ result, isLoading }: ATSPanelProps) {
  if (isLoading) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-48 mb-4"></div>
          <div className="space-y-3">
            <div className="h-4 bg-gray-200 rounded w-full"></div>
            <div className="h-4 bg-gray-200 rounded w-5/6"></div>
          </div>
        </div>
      </div>
    );
  }

  if (!result) {
    return null;
  }

  // Handle no job description
  if (result.score === null) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">ATS Analysis</h3>
        <p className="text-gray-600">
          Provide a job description to analyze keyword alignment with your resume.
        </p>
      </div>
    );
  }

  const foundKeywords = result.keywords.filter((k) => k.status === "found");
  const missingKeywords = result.keywords.filter((k) => k.status === "missing");

  return (
    <div className="bg-white rounded-lg shadow p-6 space-y-6">
      {/* Header */}
      <div>
        <h3 className="text-lg font-semibold text-gray-900 mb-2">ATS Analysis</h3>
        <p className="text-sm text-gray-600">
          Keyword match against job description
        </p>
      </div>

      {/* Score Card */}
      <div className={`rounded-lg p-6 ${getScoreBgColor(result.score)}`}>
        <div className="flex items-center justify-between mb-4">
          <span className="text-gray-700 font-medium">Match Score</span>
          <span className={`text-3xl font-bold ${getScoreColor(result.score)}`}>
            {result.score}%
          </span>
        </div>
        <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
          <div
            className={`h-full ${getProgressColor(result.score)} transition-all`}
            style={{ width: `${Math.min(100, result.score)}%` }}
          ></div>
        </div>
        <div className="mt-2 text-sm text-gray-600">
          <span className="font-semibold">{result.found_count}</span> of{" "}
          <span className="font-semibold">{result.total_keywords}</span> keywords
          matched
        </div>
      </div>

      {/* Found Keywords */}
      {foundKeywords.length > 0 && (
        <div>
          <h4 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
            <span className="w-3 h-3 rounded-full bg-green-500"></span>
            Found Keywords ({foundKeywords.length})
          </h4>
          <div className="space-y-2">
            {foundKeywords.slice(0, 10).map((kw) => (
              <div
                key={kw.keyword}
                className="flex items-start justify-between p-3 bg-gray-50 rounded"
              >
                <div className="flex-1">
                  <p className="text-gray-900 font-medium">{kw.keyword}</p>
                  {kw.found_in_section && (
                    <p className="text-xs text-gray-600">
                      Found in: {kw.found_in_section}
                    </p>
                  )}
                </div>
              </div>
            ))}
            {foundKeywords.length > 10 && (
              <p className="text-sm text-gray-600 pt-2">
                +{foundKeywords.length - 10} more keywords matched
              </p>
            )}
          </div>
        </div>
      )}

      {/* Missing Keywords */}
      {missingKeywords.length > 0 && (
        <div>
          <h4 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
            <span className="w-3 h-3 rounded-full bg-amber-500"></span>
            Missing Keywords ({missingKeywords.length})
          </h4>
          <div className="space-y-2">
            {missingKeywords.slice(0, 8).map((kw) => (
              <div
                key={kw.keyword}
                className="flex items-center justify-between p-3 bg-amber-50 rounded"
              >
                <p className="text-gray-900 font-medium">{kw.keyword}</p>
                <p className="text-xs text-amber-700 font-medium">Add if applicable</p>
              </div>
            ))}
            {missingKeywords.length > 8 && (
              <p className="text-sm text-gray-600 pt-2">
                +{missingKeywords.length - 8} more keywords missing
              </p>
            )}
          </div>
        </div>
      )}

      {/* Suggestions */}
      {result.suggestions.length > 0 && (
        <div className="bg-blue-50 rounded-lg p-4 border-l-4 border-blue-500">
          <h4 className="font-semibold text-blue-900 mb-2">Suggestions</h4>
          <ul className="space-y-2">
            {result.suggestions.map((suggestion, idx) => (
              <li key={idx} className="flex gap-2 text-sm text-blue-900">
                <span className="text-blue-500 font-bold">•</span>
                <span>{suggestion}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
