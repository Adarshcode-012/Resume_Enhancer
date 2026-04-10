import React, { useState } from 'react';
import './LaTeXEditor.css';

interface LaTeXEditorProps {
  latexCode: string;
  onCodeChange?: (code: string) => void;
  onDownloadPDF?: (code: string) => void;
  isLoading?: boolean;
}

export const LaTeXEditor: React.FC<LaTeXEditorProps> = ({
  latexCode,
  onCodeChange,
  onDownloadPDF,
  isLoading = false,
}) => {
  const [activeTab, setActiveTab] = useState<'code' | 'guide'>('code');
  const [code, setCode] = useState(latexCode);

  const handleCodeChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const newCode = e.target.value;
    setCode(newCode);
    onCodeChange?.(newCode);
  };

  const handleDownloadTeX = () => {
    const element = document.createElement('a');
    const file = new Blob([code], { type: 'text/plain' });
    element.href = URL.createObjectURL(file);
    element.download = 'resume.tex';
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
  };

  const copyToClipboard = () => {
    navigator.clipboard.writeText(code);
    alert('LaTeX code copied to clipboard!');
  };

  return (
    <div className="latex-editor-container">
      <div className="latex-header">
        <h2>📄 LaTeX Resume Code</h2>
        <p>Edit and download your LaTeX resume</p>
      </div>

      <div className="latex-tabs">
        <button
          className={`tab-btn ${activeTab === 'code' ? 'active' : ''}`}
          onClick={() => setActiveTab('code')}
        >
          💻 LaTeX Code
        </button>
        <button
          className={`tab-btn ${activeTab === 'guide' ? 'active' : ''}`}
          onClick={() => setActiveTab('guide')}
        >
          📖 Compilation Guide
        </button>
      </div>

      {activeTab === 'code' && (
        <div className="latex-code-section">
          <div className="code-tooling">
            <button
              className="btn btn-secondary"
              onClick={copyToClipboard}
              disabled={isLoading}
            >
              📋 Copy to Clipboard
            </button>
            <button
              className="btn btn-primary"
              onClick={handleDownloadTeX}
              disabled={isLoading}
            >
              ⬇️ Download .tex File
            </button>
            {onDownloadPDF && (
              <button
                className="btn btn-success"
                onClick={() => onDownloadPDF(code)}
                disabled={isLoading}
              >
                📕 Compile to PDF
              </button>
            )}
          </div>

          <textarea
            className="latex-textarea"
            value={code}
            onChange={handleCodeChange}
            disabled={isLoading}
            spellCheck="false"
          />

          <div className="code-stats">
            <span>Lines: {code.split('\n').length}</span>
            <span>Characters: {code.length}</span>
          </div>
        </div>
      )}

      {activeTab === 'guide' && (
        <div className="latex-guide-section">
          <h3>📚 How to Compile Your LaTeX Resume</h3>

          <div className="guide-option">
            <h4>Option 1: Online (Easiest)</h4>
            <p>Use free online LaTeX editors - no installation needed:</p>
            <ul>
              <li>
                <a href="https://www.overleaf.com" target="_blank" rel="noopener noreferrer">
                  Overleaf.com
                </a>
                {' '}- Professional LaTeX editor with templates
              </li>
              <li>
                <a href="https://latexbase.com" target="_blank" rel="noopener noreferrer">
                  LaTeXBase.com
                </a>
                {' '}- Simple, instant compilation
              </li>
            </ul>
            <p><strong>Steps:</strong></p>
            <ol>
              <li>Click "Download .tex File" button above</li>
              <li>Go to Overleaf or LaTeXBase</li>
              <li>Create new project and upload the .tex file</li>
              <li>Click "Compile" or "Build" button</li>
              <li>Download the generated PDF</li>
            </ol>
          </div>

          <div className="guide-option">
            <h4>Option 2: Local (Windows)</h4>
            <p>Compile on your computer:</p>
            <ol>
              <li>Download and install <a href="https://miktex.org/" target="_blank" rel="noopener noreferrer">MikTeX</a></li>
              <li>Save the .tex file to a folder</li>
              <li>Open Command Prompt in that folder</li>
              <li>Run: <code>pdflatex resume.tex</code></li>
              <li>Wait for compilation (takes ~5 seconds)</li>
              <li>A <code>resume.pdf</code> file will be created</li>
            </ol>
          </div>

          <div className="guide-option">
            <h4>Option 3: Local (Mac/Linux)</h4>
            <p>Using TeX Live or MacTeX:</p>
            <ol>
              <li>Install TeX Live: <code>sudo apt-get install texlive-full</code> (Linux) or <a href="https://tug.org/mactex/" target="_blank" rel="noopener noreferrer">MacTeX</a> (Mac)</li>
              <li>Save the .tex file</li>
              <li>In terminal, run: <code>pdflatex resume.tex</code></li>
              <li>Your PDF is ready!</li>
            </ol>
          </div>

          <div className="guide-option">
            <h4>❓ Need Help?</h4>
            <p>
              LaTeX is powerful but has a learning curve. If you encounter errors:
            </p>
            <ul>
              <li>Check the error message - it usually points to the line with the problem</li>
              <li>Copy-paste your LaTeX code into <a href="https://www.overleaf.com" target="_blank" rel="noopener noreferrer">Overleaf</a> for better error messages</li>
              <li>Reference: <a href="https://www.latex-project.org/" target="_blank" rel="noopener noreferrer">LaTeX Project</a></li>
            </ul>
          </div>
        </div>
      )}

      <div className="latex-note">
        <strong>💡 Note:</strong> This LaTeX code is optimized for PDF generation. You can:
        <ul>
          <li>Download the .tex file and compile it yourself</li>
          <li>Edit the code directly to customize formatting</li>
          <li>Use Overleaf for instant compilation</li>
          <li>Share your .tex file with others</li>
        </ul>
      </div>
    </div>
  );
};

export default LaTeXEditor;
