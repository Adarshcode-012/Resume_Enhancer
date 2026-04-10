import React, { useState, useEffect } from 'react'
import { generateLaTeX } from '../services/api'
import type { ResumeData, EnhancedResumeData } from '../types'
import './SplitEditorView.css'

interface SplitEditorViewProps {
  isOpen: boolean
  onClose: () => void
  resumeData: ResumeData | null
  enhancedData: EnhancedResumeData | null
  editorSections: any[]
}

export const SplitEditorView: React.FC<SplitEditorViewProps> = ({
  isOpen,
  onClose,
  resumeData,
  enhancedData,
  editorSections,
}) => {
  const [viewMode, setViewMode] = useState<'split' | 'latex' | 'text'>('split')
  const [latexCode, setLatexCode] = useState('')
  const [isGenerating, setIsGenerating] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [textContent, setTextContent] = useState('')

  // Build text content from editor sections
  useEffect(() => {
    let content = ''
    editorSections.forEach((section) => {
      if (section.content) {
        const tempDiv = document.createElement('div')
        tempDiv.innerHTML = section.content
        content += `${section.title}:\n${tempDiv.innerText}\n\n`
      }
    })
    setTextContent(content)
  }, [editorSections])

  // Generate LaTeX whenever enhanced data or resume data changes
  useEffect(() => {
    const generateLatex = async () => {
      if (!enhancedData || !resumeData) {
        setLatexCode('')
        return
      }

      setIsGenerating(true)
      setError(null)
      try {
        const code = await generateLaTeX({
          enhanced_data: enhancedData,
          resume_data: resumeData,
        })
        setLatexCode(code)
      } catch (err) {
        setError(
          err instanceof Error ? err.message : 'Failed to generate LaTeX'
        )
        console.error('LaTeX generation failed:', err)
      } finally {
        setIsGenerating(false)
      }
    }

    generateLatex()
  }, [enhancedData, resumeData])

  if (!isOpen) return null

  return (
    <div className="split-editor-overlay">
      <div className="split-editor-container">
        {/* Header */}
        <div className="split-editor-header">
          <div className="split-editor-title">
            <h2>📄 Overleaf Editor View</h2>
            <p>Edit and preview your resume in real-time</p>
          </div>

          {/* View Mode Controls */}
          <div className="split-editor-controls">
            <div className="view-mode-buttons">
              <button
                className={`mode-btn ${viewMode === 'split' ? 'active' : ''}`}
                onClick={() => setViewMode('split')}
                title="Split view"
              >
                ⊟ Split
              </button>
              <button
                className={`mode-btn ${viewMode === 'text' ? 'active' : ''}`}
                onClick={() => setViewMode('text')}
                title="Text content only"
              >
                📝 Text
              </button>
              <button
                className={`mode-btn ${viewMode === 'latex' ? 'active' : ''}`}
                onClick={() => setViewMode('latex')}
                title="LaTeX code only"
              >
                ⌨️ Code
              </button>
            </div>

            <button
              className="close-btn"
              onClick={onClose}
              title="Close editor"
            >
              ✕
            </button>
          </div>
        </div>

        {/* Error Message */}
        {error && (
          <div className="split-editor-error">
            <span>⚠️ {error}</span>
            <button onClick={() => setError(null)}>Dismiss</button>
          </div>
        )}

        {/* Loading State */}
        {isGenerating && (
          <div className="split-editor-loading">
            <div className="spinner"></div>
            <p>Generating LaTeX...</p>
          </div>
        )}

        {/* Editor Content */}
        <div className="split-editor-content">
          {/* Text View */}
          {(viewMode === 'split' || viewMode === 'text') && (
            <div className={`editor-pane ${viewMode === 'split' ? 'half' : 'full'}`}>
              <div className="pane-header">
                <h3>📝 Text Content</h3>
              </div>
              <div className="text-content">
                <pre>{textContent || '(No content yet)'}</pre>
              </div>
            </div>
          )}

          {/* LaTeX View */}
          {(viewMode === 'split' || viewMode === 'latex') && (
            <div className={`editor-pane ${viewMode === 'split' ? 'half' : 'full'}`}>
              <div className="pane-header">
                <h3>⌨️ LaTeX Code</h3>
                <div className="pane-actions">
                  <button
                    className="copy-btn"
                    onClick={() => {
                      navigator.clipboard.writeText(latexCode)
                      alert('LaTeX code copied!')
                    }}
                    title="Copy code"
                  >
                    📋 Copy
                  </button>
                  <button
                    className="download-btn"
                    onClick={() => {
                      const element = document.createElement('a')
                      const file = new Blob([latexCode], { type: 'text/plain' })
                      element.href = URL.createObjectURL(file)
                      element.download = 'resume.tex'
                      document.body.appendChild(element)
                      element.click()
                      document.body.removeChild(element)
                    }}
                    title="Download .tex file"
                  >
                    ⬇️ Download
                  </button>
                </div>
              </div>
              <textarea
                className="latex-code"
                value={latexCode}
                readOnly
                spellCheck="false"
              />
            </div>
          )}
        </div>

        {/* Footer Stats */}
        <div className="split-editor-footer">
          <span>Lines: {latexCode.split('\n').length}</span>
          <span>•</span>
          <span>Characters: {latexCode.length}</span>
          {latexCode && (
            <>
              <span>•</span>
              <span>Size: {(latexCode.length / 1024).toFixed(2)} KB</span>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
