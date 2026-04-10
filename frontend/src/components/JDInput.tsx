import { useCallback } from "react";

const MAX_CHARS = 3000;

interface JDInputProps {
  value: string;
  onChange: (value: string) => void;
}

export default function JDInput({ value, onChange }: JDInputProps) {
  const handleChange = useCallback(
    (e: React.ChangeEvent<HTMLTextAreaElement>) => {
      const text = e.target.value;
      if (text.length <= MAX_CHARS) {
        onChange(text);
      }
    },
    [onChange]
  );

  const charCount = value.length;
  const isNearLimit = charCount > MAX_CHARS * 0.9;

  return (
    <div className="rounded-xl border border-border bg-card p-5 space-y-3">
      {/* Header */}
      <div className="flex items-center gap-3">
        <h3 className="font-semibold text-text-primary text-sm">
          Paste job description
        </h3>
        <span className="px-2 py-0.5 rounded-full text-xs bg-accent/10 text-accent border border-accent/20">
          Optional — for ATS matching
        </span>
      </div>

      {/* Textarea */}
      <textarea
        value={value}
        onChange={handleChange}
        placeholder="Paste the job description here to get keyword suggestions and ATS score..."
        rows={5}
        maxLength={MAX_CHARS}
        className="
          w-full px-4 py-3 rounded-lg resize-none
          bg-bg-dark border border-border
          text-text-primary text-sm leading-relaxed
          placeholder:text-text-secondary/40
          focus:border-accent/50 focus:outline-none
          transition-colors
        "
      />

      {/* Character counter */}
      <div className="flex justify-end">
        <span
          className={`text-xs transition-colors ${
            isNearLimit ? "text-amber-400" : "text-text-secondary/50"
          }`}
        >
          {charCount.toLocaleString()} / {MAX_CHARS.toLocaleString()}
        </span>
      </div>
    </div>
  );
}
