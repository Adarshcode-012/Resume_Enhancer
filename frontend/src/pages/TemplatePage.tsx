import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useResume } from "../context/ResumeContext";
import Spinner from "../components/Spinner";

interface BuiltinTemplate {
  id: string;
  name: string;
  filename: string;
  description: string;
}

interface TemplateUploadResponse {
  template_id: string;
  name: string;
  message: string;
  template_mode: 'tokenized' | 'smart';
  detected_sections: string[];
  confidence: number;
}

export default function TemplatePage() {
  const navigate = useNavigate();
  const { enhancedData, setTemplateChoice, setTemplateMode } = useResume();

  const [builtinTemplates, setBuiltinTemplates] = useState<BuiltinTemplate[]>(
    []
  );
  const [selectedTemplate, setSelectedTemplate] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [uploadResult, setUploadResult] = useState<TemplateUploadResponse | null>(null);

  // Fetch built-in templates
  useEffect(() => {
    const fetchTemplates = async () => {
      try {
        const apiUrl = import.meta.env.VITE_API_URL || "";
        const res = await fetch(`${apiUrl}/api/templates/builtin`);
        if (!res.ok) throw new Error("Failed to fetch templates");
        const templates: BuiltinTemplate[] = await res.json();
        setBuiltinTemplates(templates);
        // Pre-select first template
        if (templates.length > 0) {
          setSelectedTemplate(`builtin:${templates[0].id}`);
        }
      } catch (error) {
        console.error("Error fetching templates:", error);
      } finally {
        setIsLoading(false);
      }
    };
    fetchTemplates();
  }, []);

  // Redirect if no enhanced data
  if (!enhancedData && !isLoading) {
    navigate("/", { replace: true });
  }

  const handleTemplateSelect = (templateId: string) => {
    const selected = `builtin:${templateId}`;
    setSelectedTemplate(selected);
    setTemplateChoice(selected);
    setTemplateMode('builtin');
  };

  const handleTemplateUpload = async (
    event: React.ChangeEvent<HTMLInputElement>
  ) => {
    const file = event.target.files?.[0];
    if (!file) return;

    // Validate file type
    const validMimeTypes = [
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ];
    if (!validMimeTypes.includes(file.type)) {
      setUploadError("Please upload a .docx file");
      return;
    }

    setIsUploading(true);
    setUploadError(null);
    setUploadResult(null);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const apiUrl = import.meta.env.VITE_API_URL || "";
      const res = await fetch(`${apiUrl}/api/upload/template`, {
        method: "POST",
        body: formData,
      });

      if (!res.ok) {
        const error = await res.json();
        throw new Error(error.detail || "Upload failed");
      }

      const result: TemplateUploadResponse = await res.json();
      const customTemplate = `custom:${result.template_id}`;
      setSelectedTemplate(customTemplate);
      setTemplateChoice(customTemplate);
      setTemplateMode(result.template_mode as 'tokenized' | 'smart');
      setUploadResult(result);
      setUploadError(null);

      // Reset file input
      event.target.value = "";

      // Clear success message after 5 seconds
      setTimeout(() => setUploadResult(null), 5000);
    } catch (error) {
      const message = error instanceof Error ? error.message : "Upload failed";
      setUploadError(message);
    } finally {
      setIsUploading(false);
    }
  };

  const handleContinue = () => {
    if (!selectedTemplate) return;
    navigate("/results");
  };

  if (isLoading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-screen bg-gray-50">
        <Spinner />
      </div>
    );
  }

  return (
    <main className="max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-12">
        <div className="text-center mb-12">
          <p className="text-xs text-text-secondary uppercase tracking-wider mb-2">
            Step 3 of 6
          </p>
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            Choose a Resume Template
          </h1>
          <p className="text-lg text-gray-600">
            Select from our professionally designed templates or upload your own
            .docx template
          </p>
        </div>

        {/* Built-in Templates Grid */}
        <div className="mb-12">
          <h2 className="text-2xl font-semibold text-gray-900 mb-6">
            Built-in Templates
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {builtinTemplates.map((template) => {
              const isSelected = selectedTemplate === `builtin:${template.id}`;
              return (
                <div
                  key={template.id}
                  onClick={() => handleTemplateSelect(template.id)}
                  className={`p-6 border-2 rounded-lg cursor-pointer transition-all ${
                    isSelected
                      ? "border-teal-500 bg-teal-50 shadow-lg"
                      : "border-gray-200 bg-white hover:border-gray-300 hover:shadow-md"
                  }`}
                >
                  <div className="mb-4 h-32 bg-gradient-to-br from-gray-100 to-gray-200 rounded flex items-center justify-center">
                    <div className="text-center">
                      <div className="text-gray-400 text-sm font-medium">
                        Template Preview
                      </div>
                      <div className="text-gray-300 text-xs mt-1">
                        {template.filename}
                      </div>
                    </div>
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">
                    {template.name}
                  </h3>
                  <p className="text-sm text-gray-600 mb-4">
                    {template.description}
                  </p>

                  {/* Format Badges */}
                  <div className="flex gap-2 mb-4">
                    <span className="inline-block px-2 py-1 text-xs font-semibold text-white bg-teal-600 rounded">
                      PDF
                    </span>
                    <span className="inline-block px-2 py-1 text-xs font-semibold text-white bg-teal-600 rounded">
                      DOCX
                    </span>
                  </div>

                  {isSelected && (
                    <div className="flex items-center text-teal-600 text-sm font-medium">
                      <svg
                        className="w-5 h-5 mr-2"
                        fill="currentColor"
                        viewBox="0 0 20 20"
                      >
                        <path
                          fillRule="evenodd"
                          d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                          clipRule="evenodd"
                        />
                      </svg>
                      Selected
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>

        {/* Info Note */}
        <div className="mb-12 p-4 bg-blue-50 border border-blue-200 rounded-lg">
          <p className="text-sm text-blue-700">
            <strong>Built-in templates</strong> export as both PDF and DOCX.
            <strong className="ml-1">Custom .docx uploads</strong> export as DOCX
            only.
          </p>
        </div>

        {/* Divider */}
        <div style={{
          display: 'flex', alignItems: 'center', gap: '1rem',
          margin: '1.5rem 0'
        }}>
          <div style={{ flex: 1, height: '0.5px',
                        background: 'var(--color-border-tertiary, #e5e7eb)' }}/>
          <span style={{ fontSize: '12px',
                         color: 'var(--color-text-tertiary, #6b7280)' }}>
            or use your own
          </span>
          <div style={{ flex: 1, height: '0.5px',
                        background: 'var(--color-border-tertiary, #e5e7eb)' }}/>
        </div>

        {/* Custom Template Upload */}
        <div className="mb-12">
          <h2 className="text-2xl font-semibold text-gray-900 mb-6">
            Upload your own template
          </h2>
          <div className="border-2 border-dashed border-gray-300 rounded-lg p-8">
            <div className="text-center">
              <div className="flex justify-center mb-2">
                <span className="inline-block px-3 py-1 text-xs font-semibold text-white bg-amber-600 rounded">
                  DOCX ONLY
                </span>
              </div>
              <svg
                className="mx-auto h-12 w-12 text-gray-400"
                stroke="currentColor"
                fill="none"
                viewBox="0 0 48 48"
              >
                <path
                  d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-8l-3.172-3.172a4 4 0 00-5.656 0L28 20M12 28l3.172-3.172a4 4 0 015.656 0L28 28"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
              <label htmlFor="custom-template" className="mt-4 block">
                <span className="mt-2 block text-sm font-semibold text-gray-900">
                  Upload your own template
                </span>
                <input
                  id="custom-template"
                  type="file"
                  accept=".docx,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                  onChange={handleTemplateUpload}
                  disabled={isUploading}
                  className="mt-2 block w-full"
                />
                <p className="mt-3 text-sm text-gray-700 mb-2">
                  Upload any <strong>.docx resume template</strong> — our AI will automatically detect the layout and fill it with your enhanced resume content.
                </p>
                <p className="text-xs text-gray-600 mb-3">
                  Alternatively, download our sample template with placeholder tokens if you prefer token-based filling.
                </p>
                <a
                  href={(import.meta.env.VITE_API_URL || "") + "/api/templates/sample-download"}
                  style={{ fontSize: '12px', color: '#1D9E75', textDecoration: 'none', fontWeight: '500' }}
                >
                  ↓ Download sample template with tokens (optional)
                </a>
              </label>
            </div>

            {isUploading && (
              <div className="mt-4 flex justify-center">
                <Spinner />
              </div>
            )}

            {uploadError && (
              <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded text-red-600 text-sm">
                {uploadError}
              </div>
            )}

            {uploadResult && (
              <div style={{
                marginTop: '1rem',
                padding: '0.75rem 1rem',
                background: 'var(--color-background-secondary, #f9fafb)',
                borderRadius: 'var(--border-radius-md, 6px)',
                border: '0.5px solid var(--color-border-tertiary, #e5e7eb)'
              }}>
                <p style={{ fontSize: '13px', fontWeight: 500,
                            color: 'var(--color-text-primary, #111827)',
                            marginBottom: '4px' }}>
                  {uploadResult.template_mode === 'smart'
                    ? '✓ Template analyzed automatically'
                    : '✓ Template tokens detected'}
                </p>
                <p style={{ fontSize: '12px',
                            color: 'var(--color-text-secondary, #6b7280)',
                            marginBottom: '4px' }}>
                  Detected sections:{' '}
                  {uploadResult.detected_sections.join(', ')}
                </p>
                <p style={{ fontSize: '12px',
                            color: uploadResult.confidence >= 0.6
                              ? '#0F6E56' : '#854F0B' }}>
                  Confidence:{' '}
                  {Math.round(uploadResult.confidence * 100)}%
                  {uploadResult.confidence < 0.6 &&
                    ' — AI will assist with mapping'}
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Continue Button */}
        <div className="flex justify-center">
          <button
            onClick={handleContinue}
            disabled={!selectedTemplate}
            className={`px-8 py-3 rounded-lg font-semibold transition-all ${
              selectedTemplate
                ? "bg-teal-600 text-white hover:bg-teal-700 shadow-md hover:shadow-lg"
                : "bg-gray-300 text-gray-500 cursor-not-allowed"
            }`}
          >
            Continue to Generate Resume
          </button>
        </div>
    </main>
  );
}
