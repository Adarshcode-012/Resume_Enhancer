interface ColorPickerProps {
  selectedColor: string | null;
  onColorChange: (color: string | null) => void;
}

const COLORS = [
  { name: "none", label: "None", value: null },
  { name: "teal", label: "Teal", value: "#1D9E75" },
  { name: "navy", label: "Navy", value: "#185FA5" },
  { name: "purple", label: "Purple", value: "#534AB7" },
  { name: "burgundy", label: "Burgundy", value: "#993556" },
  { name: "amber", label: "Amber", value: "#854F0B" },
  { name: "charcoal", label: "Charcoal", value: "#2C2C2A" },
];

export default function ColorPicker({ selectedColor, onColorChange }: ColorPickerProps) {
  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h3 className="text-sm font-semibold text-gray-900 mb-4">Resume Accent Color</h3>
      <div className="flex flex-wrap gap-3">
        {COLORS.map((color) => (
          <button
            key={color.name}
            onClick={() => onColorChange(color.value)}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg border-2 transition-all ${
              selectedColor === color.value
                ? "border-gray-900 bg-gray-50"
                : "border-gray-200 hover:border-gray-300"
            }`}
            title={color.label}
          >
            <div
              className="w-5 h-5 rounded border border-gray-300"
              style={{
                backgroundColor: color.value || "#ffffff",
                borderColor: color.value || "#d1d5db",
              }}
            />
            <span className="text-xs font-medium text-gray-700">{color.label}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
