import { useEffect, useRef, useState } from "react";

export interface SectionState {
  id: string;
  sectionName: string;
  originalText: string;
  enhancedText: string;
  currentText: string;
  status: "needs_review" | "accepted" | "editing" | "reverted";
}

interface SectionReviewCardProps {
  section: SectionState;
  onStatusChange: (id: string, status: SectionState["status"]) => void;
  onTextChange: (id: string, text: string) => void;
  accentColor: string | null;
}

function getStatusBadge(status: SectionState["status"]) {
  const styles = {
    needs_review: "bg-blue-100 text-blue-900",
    accepted: "bg-green-100 text-green-900",
    editing: "bg-purple-100 text-purple-900",
    reverted: "bg-yellow-100 text-yellow-900",
  };
  const labels = {
    needs_review: "Needs Review",
    accepted: "Accepted ✓",
    editing: "Editing...",
    reverted: "Reverted",
  };
  return (
    <span className={`px-3 py-1 rounded-full text-xs font-semibold ${styles[status]}`}>
      {labels[status]}
    </span>
  );
}

function getBorderColor(status: SectionState["status"], accentColor: string | null) {
  if (status === "accepted") {
    return accentColor ? `border-2` : "border-2 border-green-500";
  }
  if (status === "editing") return "border-2 border-blue-500";
  if (status === "reverted") return "border-2 border-gray-300";
  return "border-2 border-gray-200";
}

export default function SectionReviewCard({
  section,
  onStatusChange,
  onTextChange,
  accentColor,
}: SectionReviewCardProps) {
  const [isEditingLocally, setIsEditingLocally] = useState(false);
  const [editText, setEditText] = useState(section.currentText);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current && section.status === "editing") {
      textareaRef.current.style.height = "auto";
      textareaRef.current.style.height = Math.min(textareaRef.current.scrollHeight, 300) + "px";
    }
  }, [editText, section.status]);

  const handleEdit = () => {
    setEditText(section.currentText);
    setIsEditingLocally(true);
    onStatusChange(section.id, "editing");
  };

  const handleAccept = () => {
    onStatusChange(section.id, "accepted");
  };

  const handleRevert = () => {
    const reverted = section.originalText;
    onTextChange(section.id, reverted);
    onStatusChange(section.id, "reverted");
    setIsEditingLocally(false);
  };

  const handleSaveEdit = () => {
    onTextChange(section.id, editText);
    setIsEditingLocally(false);
    onStatusChange(section.id, "accepted");
  };

  const handleCancelEdit = () => {
    setEditText(section.currentText);
    setIsEditingLocally(false);
    onStatusChange(section.id, "needs_review");
  };

  const displayText = isEditingLocally ? editText : section.currentText;
  const borderColorClass = getBorderColor(section.status, accentColor);

  return (
    <div
      className={`rounded-lg p-6 bg-white ${borderColorClass}`}
      style={
        section.status === "accepted" && accentColor
          ? { borderColor: accentColor }
          : undefined
      }
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-900">{section.sectionName}</h3>
        {getStatusBadge(section.status)}
      </div>

      {/* Content */}
      {section.status === "editing" && isEditingLocally ? (
        <textarea
          ref={textareaRef}
          value={editText}
          onChange={(e) => setEditText(e.target.value)}
          className="w-full p-3 border border-gray-300 rounded-lg font-mono text-sm text-gray-900 resize-none focus:outline-none focus:ring-2 focus:ring-blue-500"
          placeholder="Edit content..."
          style={{ maxHeight: "300px" }}
        />
      ) : (
        <div className="space-y-4">
          {/* Original vs Enhanced comparison */}
          <div className="grid grid-cols-2 gap-4">
            {/* Original */}
            <div className="bg-gray-50 p-3 rounded border border-gray-200">
              <p className="text-xs font-semibold text-gray-600 mb-2">ORIGINAL</p>
              <p className="text-sm text-gray-700 whitespace-pre-wrap break-words">
                {section.originalText || "(empty)"}
              </p>
            </div>

            {/* Current/Enhanced */}
            <div className="bg-blue-50 p-3 rounded border border-blue-200">
              <p className="text-xs font-semibold text-blue-600 mb-2">ENHANCED</p>
              <p className="text-sm text-gray-700 whitespace-pre-wrap break-words">
                {displayText || "(empty)"}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Action Buttons */}
      <div className="flex gap-3 mt-4">
        {section.status === "editing" && isEditingLocally ? (
          <>
            <button
              onClick={handleSaveEdit}
              className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 text-sm font-medium transition"
            >
              Save & Accept
            </button>
            <button
              onClick={handleCancelEdit}
              className="px-4 py-2 bg-gray-300 text-gray-900 rounded-lg hover:bg-gray-400 text-sm font-medium transition"
            >
              Cancel
            </button>
          </>
        ) : (
          <>
            <button
              onClick={handleEdit}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 text-sm font-medium transition"
            >
              Edit
            </button>
            <button
              onClick={handleAccept}
              disabled={section.status === "accepted"}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition ${
                section.status === "accepted"
                  ? "bg-gray-200 text-gray-400 cursor-not-allowed"
                  : "bg-green-600 text-white hover:bg-green-700"
              }`}
            >
              Accept
            </button>
            <button
              onClick={handleRevert}
              className="px-4 py-2 bg-gray-500 text-white rounded-lg hover:bg-gray-600 text-sm font-medium transition"
            >
              Revert
            </button>
          </>
        )}
      </div>
    </div>
  );
}
