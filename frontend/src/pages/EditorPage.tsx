import { useState, useEffect, useCallback, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import Editor from '@monaco-editor/react'
import { useResume } from '../context/ResumeContext'
import { compileLatex as compileLatexAPI } from '../services/api'
import axios from 'axios'

// Use Vite proxy in dev, direct URL in production
const API_URL = import.meta.env.DEV ? '' : (import.meta.env.VITE_API_URL || '')

interface LatexResponse {
  latex: string
}

export default function EditorPage() {
  const navigate = useNavigate()
  const {
    resumeData,
    enhancedData,
    tokenUsage,
  } = useResume()

  const [latexCode, setLatexCode] = useState<string>('')
  const [pdfUrl, setPdfUrl] = useState<string | null>(null)
  const [isLoadingLatex, setIsLoadingLatex] = useState(true)
  const [isCompiling, setIsCompiling] = useState(false)
  const [compileError, setCompileError] = useState<string | null>(null)
  const [latexError, setLatexError] = useState<string | null>(null)
  const [canCompileServer, setCanCompileServer] = useState<boolean | null>(null)
  const iframeRef = useRef<HTMLIFrameElement>(null)

  const [isGeneratingReadme, setIsGeneratingReadme] = useState(false)
  const [isGeneratingPortfolio, setIsGeneratingPortfolio] = useState(false)

  // Automation portal base URL (Flask runs on 5000 locally)
  const PORTAL_URL = 'http://localhost:5000'

  // ── Build shared payload for README / Portfolio ────────
  const buildPortalPayload = useCallback((theme?: string) => {
    if (!resumeData) return null
    return {
      contact: {
        full_name: resumeData.contact?.full_name || '',
        email:     resumeData.contact?.email     || '',
        phone:     resumeData.contact?.phone     || '',
        linkedin:  (resumeData.contact as any)?.linkedin || (resumeData.contact as any)?.linkedin_url || '',
        github:    (resumeData.contact as any)?.github   || (resumeData.contact as any)?.github_url   || '',
      },
      enhanced: enhancedData
        ? {
            objective:       enhancedData.objective,
            skills_formatted: enhancedData.skills_formatted,
            experience:      enhancedData.experience,
            projects:        enhancedData.projects,
            achievements:    enhancedData.achievements,
          }
        : {},
      objective:       resumeData.objective        || '',
      education:       resumeData.education        || [],
      skills:          resumeData.skills           || [],
      experience:      resumeData.experience       || [],
      projects:        resumeData.projects         || [],
      certifications:  resumeData.certifications   || [],
      achievements:    resumeData.achievements     || [],
      extracurricular: (resumeData as any).extracurricular || [],
      domain:          resumeData.domain           || 'Software Engineer',
      ...(theme ? { theme } : {}),
    }
  }, [resumeData, enhancedData])

  // ── GitHub README download ─────────────────────────────
  const generateReadme = useCallback(async () => {
    const payload = buildPortalPayload()
    if (!payload) return
    setIsGeneratingReadme(true)
    try {
      const res = await fetch(`${PORTAL_URL}/readme/generate-json`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify(payload),
      })
      if (!res.ok) {
        const err = await res.json().catch(() => ({ error: 'Unknown error' }))
        alert(`README generation failed: ${err.error || res.statusText}`)
        return
      }
      const blob = await res.blob()
      const url  = URL.createObjectURL(blob)
      const a    = document.createElement('a')
      const name = resumeData?.contact?.full_name?.replace(/\s+/g, '_') || 'resume'
      a.href     = url
      a.download = `${name}_github_readme.md`
      a.click()
      URL.revokeObjectURL(url)
    } catch (err: any) {
      alert(`Could not reach Automation Portal (localhost:5000). Make sure it is running.\n\n${err?.message || err}`)
    } finally {
      setIsGeneratingReadme(false)
    }
  }, [buildPortalPayload, resumeData])

  // ── Portfolio download ────────────────────────────────
  const generatePortfolio = useCallback(async (theme = 'blue') => {
    const payload = buildPortalPayload(theme)
    if (!payload) return
    setIsGeneratingPortfolio(true)
    try {
      const res = await fetch(`${PORTAL_URL}/portfolio/generate-json`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify(payload),
      })
      if (!res.ok) {
        const err = await res.json().catch(() => ({ error: 'Unknown error' }))
        alert(`Portfolio generation failed: ${err.error || res.statusText}`)
        return
      }
      const blob = await res.blob()
      const url  = URL.createObjectURL(blob)
      const a    = document.createElement('a')
      const name = resumeData?.contact?.full_name?.replace(/\s+/g, '_') || 'portfolio'
      a.href     = url
      a.download = `${name}_portfolio.html`
      a.click()
      URL.revokeObjectURL(url)
    } catch (err: any) {
      alert(`Could not reach Automation Portal (localhost:5000). Make sure it is running.\n\n${err?.message || err}`)
    } finally {
      setIsGeneratingPortfolio(false)
    }
  }, [buildPortalPayload, resumeData])

  // ── Build the payload for /api/generate-latex ──────────
  const buildLatexPayload = useCallback(() => {
    if (!resumeData) return null

    const contact = {
      full_name: resumeData.contact?.full_name || '',
      email: resumeData.contact?.email || '',
      phone: resumeData.contact?.phone || '',
      linkedin_url: (resumeData.contact as any)?.linkedin || (resumeData.contact as any)?.linkedin_url || '',
      github_url: (resumeData.contact as any)?.github || (resumeData.contact as any)?.github_url || '',
      location: (resumeData.contact as any)?.location || '',
    }

    const education = (resumeData.education || []).map((e: any) => ({
      school: e.institution || e.school || '',
      institution: e.institution || '',
      degree: e.degree || '',
      year: e.year_range || e.year || '',
      year_range: e.year_range || '',
      cgpa_or_percentage: e.cgpa_or_percentage || '',
    }))

    const experience = (enhancedData?.experience || resumeData.experience || []).map((e: any) => ({
      job_title: e.role || e.job_title || '',
      role: e.role || '',
      company: e.company || '',
      dates: e.duration || e.dates || '',
      duration: e.duration || '',
      technologies: e.tech_stack || e.technologies || '',
      tech_stack: e.tech_stack || '',
      location: e.location || '',
      bullets: (() => {
        if (Array.isArray(e.bullets) && e.bullets.length > 0) return e.bullets
        if (e.description) {
          return e.description.split('\n').map((l: string) => l.trim()).filter(Boolean)
        }
        return []
      })(),
      description: e.description || '',
    }))

    const projects = (enhancedData?.projects || resumeData.projects || []).map((p: any) => ({
      name: p.title || p.name || '',
      title: p.title || '',
      technologies: p.tech_stack || p.technologies || '',
      tech_stack: p.tech_stack || '',
      github_url: p.github_url || '',
      description: p.description || '',
    }))

    return {
      contact,
      objective: enhancedData?.objective || resumeData.objective || '',
      education,
      skills: enhancedData?.skills_formatted || (resumeData.skills || []).join('\n'),
      experience,
      projects,
      achievements: enhancedData?.achievements || resumeData.achievements || [],
      certifications: resumeData.certifications || [],
    }
  }, [resumeData, enhancedData])

  // ── Fetch initial LaTeX from backend ───────────────────
  useEffect(() => {
    const fetchLatex = async () => {
      const payload = buildLatexPayload()
      if (!payload) {
        setLatexError('No resume data found. Please start over.')
        setIsLoadingLatex(false)
        return
      }
      try {
        setIsLoadingLatex(true)
        setLatexError(null)
        const res = await axios.post<LatexResponse>(
          `${API_URL}/api/generate-latex`,
          payload
        )
        setLatexCode(res.data.latex)
      } catch (err) {
        console.error('Failed to generate LaTeX:', err)
        setLatexError('Failed to generate LaTeX. Please try again.')
      } finally {
        setIsLoadingLatex(false)
      }
    }
    fetchLatex()
  }, [buildLatexPayload])

  // ── Check if server can compile LaTeX ─────────────────
  useEffect(() => {
    const check = async () => {
      try {
        await axios.get(`${API_URL}/api/latex-compile-available`)
        setCanCompileServer(true)
      } catch {
        setCanCompileServer(false)
      }
    }
    check()
  }, [])

  // ── Compile LaTeX to PDF via server ───────────────────
  const compileLatex = useCallback(async () => {
    if (!latexCode.trim()) return
    setIsCompiling(true)
    setCompileError(null)
    try {
      const blob = await compileLatexAPI(latexCode)
      const url = URL.createObjectURL(blob)
      if (pdfUrl) URL.revokeObjectURL(pdfUrl)
      setPdfUrl(url)
    } catch (err: any) {
      const msg = err?.message || 'Compilation failed.'
      setCompileError(msg)
    } finally {
      setIsCompiling(false)
    }
  }, [latexCode, pdfUrl])

  // ── Download .tex file ─────────────────────────────────
  const downloadTex = useCallback(() => {
    const blob = new Blob([latexCode], { type: 'text/plain' })
    const url  = URL.createObjectURL(blob)
    const a    = document.createElement('a')
    a.href     = url
    a.download = 'resume.tex'
    a.click()
    URL.revokeObjectURL(url)
  }, [latexCode])

  // ── Download compiled PDF ──────────────────────────────
  const downloadPDF = useCallback(() => {
    if (!pdfUrl) return
    const a    = document.createElement('a')
    a.href     = pdfUrl
    a.download = 'resume.pdf'
    a.click()
  }, [pdfUrl])
  // ── Download Word (.docx) ─────────────────────────────
  const downloadWord = useCallback(async () => {
    if (!resumeData) return
    try {
      const contact = resumeData.contact as any
      const education = (resumeData.education || []).map((e: any) => ({
        degree:  e.degree  || '',
        school:  e.institution || e.school || '',
        year:    e.year_range  || e.year   || '',
      }))
      const experience = (
        (enhancedData as any)?.experience ||
        resumeData.experience ||
        []
      ).map((e: any) => ({
        job_title: e.job_title || e.role  || '',
        company:   e.company   || '',
        dates:     e.dates     || e.duration || '',
        bullets:   Array.isArray(e.bullets)
          ? e.bullets
          : (e.description || '')
              .split('\n')
              .map((l: string) => l.trim())
              .filter(Boolean),
      }))
      const projects = (
        (enhancedData as any)?.projects ||
        resumeData.projects ||
        []
      ).map((p: any) => ({
        name:         p.name  || p.title     || '',
        technologies: p.technologies || p.tech_stack || '',
        description:  p.description  || '',
      }))

      const skills = (() => {
        if ((enhancedData as any)?.skills_formatted)
          return (enhancedData as any).skills_formatted
        if (Array.isArray(resumeData.skills))
          return resumeData.skills.join('\n')
        return resumeData.skills || ''
      })()

      const objective = (() => {
        return (enhancedData as any)?.objective ||
               resumeData.objective || ''
      })()

      const payload = {
        contact: {
          full_name:    contact.full_name || '',
          email:        contact.email     || '',
          phone:        contact.phone     || '',
          linkedin_url: contact.linkedin_url ||
                        contact.linkedin   || '',
          github_url:   contact.github_url  ||
                        contact.github     || '',
        },
        objective,
        education,
        skills,
        experience,
        projects,
        achievements:  (enhancedData as any)?.achievements ||
                       resumeData.achievements || [],
        certifications: resumeData.certifications || [],
        accent_color:   '#1D9E75',
        template_choice: 'builtin:classic_pro',
      }

      const res = await axios.post('/api/generate', payload)
      const { docx_id } = res.data

      const link = document.createElement('a')
      link.href = `/api/download/${docx_id}?format=docx`
      link.download = 'PolishCV_Resume.docx'
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)

    } catch (err) {
      console.error('DOCX failed:', err)
      alert('Word download failed. Please try again.')
    }
  }, [
    resumeData,
    enhancedData,
  ])
  // ── Open in Overleaf ───────────────────────────────────
  const openInOverleaf = useCallback(() => {
    const form = document.createElement('form')
    form.method = 'POST'
    form.action = 'https://www.overleaf.com/docs'
    form.target = '_blank'

    const input = document.createElement('input')
    input.type  = 'hidden'
    input.name  = 'snip'
    input.value = latexCode

    form.appendChild(input)
    document.body.appendChild(form)
    form.submit()
    document.body.removeChild(form)
  }, [latexCode])

  // ── Render ─────────────────────────────────────────────
  return (
    <div style={{
      display: 'flex',
      flexDirection: 'column',
      height: 'calc(100vh - 64px)',
      background: '#1a1a2e',
      overflow: 'hidden',
    }}>

      {/* TOP BAR */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        gap: '10px',
        padding: '0 16px',
        height: '48px',
        background: '#16213e',
        borderBottom: '1px solid #0f3460',
        flexShrink: 0,
      }}>
        {/* Left: file label */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          flex: 1,
        }}>
          <svg width="16" height="16" viewBox="0 0 24 24"
            fill="none" stroke="#4ade80" strokeWidth="2">
            <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/>
            <polyline points="14 2 14 8 20 8"/>
          </svg>
          <span style={{
            fontSize: '13px',
            color: '#e2e8f0',
            fontFamily: 'monospace',
          }}>
            resume.tex
          </span>
          <button
            onClick={downloadTex}
            disabled={isLoadingLatex}
            title="Download LaTeX source"
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '3px',
              padding: '3px 6px',
              background: 'transparent',
              color: '#64748b',
              border: '1px solid #1e293b',
              borderRadius: '4px',
              fontSize: '11px',
              cursor: 'pointer',
              opacity: isLoadingLatex ? 0.4 : 1,
            }}
          >
            <svg width="11" height="11" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/>
              <polyline points="7 10 12 15 17 10"/>
              <line x1="12" y1="15" x2="12" y2="3"/>
            </svg>
            .tex
          </button>
        </div>

        {/* Centre: action buttons */}
        <div style={{ display: 'flex', gap: '8px' }}>
          <button
            onClick={compileLatex}
            disabled={isCompiling || isLoadingLatex}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              padding: '6px 16px',
              background: isCompiling ? '#166534' : '#16a34a',
              color: 'white',
              border: 'none',
              borderRadius: '6px',
              fontSize: '13px',
              fontWeight: 600,
              cursor: isCompiling ? 'wait' : 'pointer',
              opacity: isLoadingLatex ? 0.5 : 1,
            }}
          >
            <svg width="14" height="14" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" strokeWidth="2.5">
              <polygon points="5 3 19 12 5 21 5 3"/>
            </svg>
            {isCompiling ? 'Compiling...' : 'Recompile'}
          </button>

          <button
            onClick={openInOverleaf}
            disabled={isLoadingLatex}
            style={{
              padding: '6px 14px',
              background: '#4f9a5e',
              color: 'white',
              border: 'none',
              borderRadius: '6px',
              fontSize: '13px',
              fontWeight: 600,
              cursor: 'pointer',
              opacity: isLoadingLatex ? 0.5 : 1,
            }}
          >
            Open in Overleaf
          </button>

          <button
            onClick={downloadWord}
            disabled={isLoadingLatex}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              padding: '6px 14px',
              background: '#1d4ed8',
              color: 'white',
              border: 'none',
              borderRadius: '6px',
              fontSize: '13px',
              fontWeight: 600,
              cursor: 'pointer',
              opacity: isLoadingLatex ? 0.5 : 1,
            }}
          >
            <svg width="14" height="14" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/>
              <polyline points="14 2 14 8 20 8"/>
              <line x1="16" y1="13" x2="8" y2="13"/>
              <line x1="16" y1="17" x2="8" y2="17"/>
              <polyline points="10 9 9 9 8 9"/>
            </svg>
            Download Word
          </button>

          {pdfUrl && (
            <button
              onClick={downloadPDF}
              style={{
                padding: '6px 14px',
                background: '#1d4ed8',
                color: 'white',
                border: 'none',
                borderRadius: '6px',
                fontSize: '13px',
                fontWeight: 600,
                cursor: 'pointer',
              }}
            >
              Download PDF
            </button>
          )}

          {/* Divider */}
          <div style={{ width: '1px', height: '24px', background: '#1e293b', flexShrink: 0 }} />

          {/* GitHub README */}
          <button
            onClick={generateReadme}
            disabled={isGeneratingReadme || isLoadingLatex}
            title="Generate a GitHub profile README.md from your resume (requires Automation Portal on localhost:5000)"
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '5px',
              padding: '6px 12px',
              background: isGeneratingReadme ? '#1c1c2e' : '#0d1117',
              color: isGeneratingReadme ? '#6b7280' : '#c9d1d9',
              border: '1px solid #30363d',
              borderRadius: '6px',
              fontSize: '12px',
              fontWeight: 600,
              cursor: isGeneratingReadme ? 'wait' : 'pointer',
              opacity: isLoadingLatex ? 0.4 : 1,
              whiteSpace: 'nowrap',
            }}
          >
            <svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor">
              <path d="M12 0C5.37 0 0 5.37 0 12c0 5.31 3.435 9.795 8.205 11.385.6.105.825-.255.825-.57 0-.285-.015-1.23-.015-2.235-3.015.555-3.795-.735-4.035-1.41-.135-.345-.72-1.41-1.23-1.695-.42-.225-1.02-.78-.015-.795.945-.015 1.62.87 1.845 1.23 1.08 1.815 2.805 1.305 3.495.99.105-.78.42-1.305.765-1.605-2.67-.3-5.46-1.335-5.46-5.925 0-1.305.465-2.385 1.23-3.225-.12-.3-.54-1.53.12-3.18 0 0 1.005-.315 3.3 1.23.96-.27 1.98-.405 3-.405s2.04.135 3 .405c2.295-1.56 3.3-1.23 3.3-1.23.66 1.65.24 2.88.12 3.18.765.84 1.23 1.905 1.23 3.225 0 4.605-2.805 5.625-5.475 5.925.435.375.81 1.095.81 2.22 0 1.605-.015 2.895-.015 3.3 0 .315.225.69.825.57A12.02 12.02 0 0024 12c0-6.63-5.37-12-12-12z"/>
            </svg>
            {isGeneratingReadme ? 'Generating...' : 'GitHub README'}
          </button>

          {/* Portfolio */}
          <button
            onClick={() => generatePortfolio('blue')}
            disabled={isGeneratingPortfolio || isLoadingLatex}
            title="Generate a portfolio website HTML from your resume (requires Automation Portal on localhost:5000)"
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '5px',
              padding: '6px 12px',
              background: isGeneratingPortfolio ? '#1c1524' : '#13111c',
              color: isGeneratingPortfolio ? '#6b7280' : '#a78bfa',
              border: '1px solid #4c1d95',
              borderRadius: '6px',
              fontSize: '12px',
              fontWeight: 600,
              cursor: isGeneratingPortfolio ? 'wait' : 'pointer',
              opacity: isLoadingLatex ? 0.4 : 1,
              whiteSpace: 'nowrap',
            }}
          >
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="12" cy="12" r="10"/>
              <line x1="2" y1="12" x2="22" y2="12"/>
              <path d="M12 2a15.3 15.3 0 014 10 15.3 15.3 0 01-4 10 15.3 15.3 0 01-4-10 15.3 15.3 0 014-10z"/>
            </svg>
            {isGeneratingPortfolio ? 'Generating...' : 'Portfolio'}
          </button>

          {tokenUsage && (
            <div
              title={`Input: ${tokenUsage.input_tokens.toLocaleString()} tokens\nOutput: ${tokenUsage.output_tokens.toLocaleString()} tokens\nTotal: ${tokenUsage.total_tokens.toLocaleString()} tokens\nCost: $${tokenUsage.cost_usd.toFixed(5)}`}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                padding: '4px 10px',
                background: '#0f2a1a',
                border: '1px solid #166534',
                borderRadius: '6px',
                fontSize: '11px',
                color: '#4ade80',
                cursor: 'default',
                whiteSpace: 'nowrap',
              }}
            >
              <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="#4ade80" strokeWidth="2">
                <circle cx="12" cy="12" r="10"/>
                <path d="M12 8v4l3 3"/>
              </svg>
              <span style={{ color: '#86efac' }}>
                {tokenUsage.total_tokens.toLocaleString()} tokens
              </span>
              <span style={{ color: '#4b5563' }}>|</span>
              <span style={{ color: '#fbbf24' }}>
                ${tokenUsage.cost_usd.toFixed(5)}
              </span>
              <span style={{ color: '#4b5563', fontSize: '10px' }}>gpt-4o-mini</span>
            </div>
          )}
        </div>

        {/* Right: back button */}
        <button
          onClick={() => navigate('/review')}
          style={{
            padding: '6px 12px',
            background: 'transparent',
            color: '#64748b',
            border: '1px solid #1e293b',
            borderRadius: '6px',
            fontSize: '12px',
            cursor: 'pointer',
          }}
        >
          Back to Review
        </button>
      </div>

      {/* MAIN SPLIT AREA */}
      <div style={{
        display: 'flex',
        flex: 1,
        overflow: 'hidden',
      }}>

        {/* LEFT: LaTeX Code Editor */}
        <div style={{
          width: '50%',
          display: 'flex',
          flexDirection: 'column',
          borderRight: '1px solid #0f3460',
          overflow: 'hidden',
        }}>
          {/* Editor header */}
          <div style={{
            padding: '6px 14px',
            background: '#0f172a',
            borderBottom: '1px solid #1e293b',
            fontSize: '11px',
            color: '#475569',
            fontFamily: 'monospace',
          }}>
            Code Editor
          </div>

          {isLoadingLatex ? (
            <div style={{
              flex: 1,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              flexDirection: 'column',
              gap: '12px',
              color: '#64748b',
            }}>
              <svg width="24" height="24" viewBox="0 0 24 24"
                fill="none" stroke="#16a34a" strokeWidth="2"
                style={{ animation: 'spin 1s linear infinite' }}>
                <path d="M12 2v4M12 18v4M4.93 4.93l2.83 2.83M16.24 16.24l2.83 2.83M2 12h4M18 12h4M4.93 19.07l2.83-2.83M16.24 7.76l2.83-2.83"/>
              </svg>
              <span style={{ fontSize: '13px' }}>
                Generating LaTeX from your resume...
              </span>
            </div>
          ) : latexError ? (
            <div style={{
              flex: 1,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              padding: '24px',
            }}>
              <div style={{
                background: '#450a0a',
                border: '1px solid #7f1d1d',
                borderRadius: '8px',
                padding: '16px',
                color: '#fca5a5',
                fontSize: '13px',
                textAlign: 'center',
                maxWidth: '360px',
              }}>
                <p style={{ fontWeight: 600, marginBottom: '8px' }}>
                  Error
                </p>
                <p>{latexError}</p>
              </div>
            </div>
          ) : (
            <Editor
              height="100%"
              language="latex"
              theme="vs-dark"
              value={latexCode}
              onChange={(val) => setLatexCode(val || '')}
              options={{
                fontSize: 13,
                fontFamily: "'JetBrains Mono', 'Fira Code', monospace",
                lineNumbers: 'on',
                minimap: { enabled: false },
                wordWrap: 'on',
                scrollBeyondLastLine: false,
                renderWhitespace: 'none',
                folding: true,
                bracketPairColorization: { enabled: true },
                tabSize: 2,
                automaticLayout: true,
                padding: { top: 8, bottom: 8 },
                scrollbar: {
                  verticalScrollbarSize: 8,
                  horizontalScrollbarSize: 8,
                },
              }}
            />
          )}
        </div>

        {/* RIGHT: PDF Preview */}
        <div style={{
          width: '50%',
          display: 'flex',
          flexDirection: 'column',
          background: '#0f172a',
          overflow: 'hidden',
        }}>
          {/* Preview header */}
          <div style={{
            padding: '6px 14px',
            background: '#0f172a',
            borderBottom: '1px solid #1e293b',
            fontSize: '11px',
            color: '#475569',
            fontFamily: 'monospace',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}>
            <span>PDF Preview</span>
            {canCompileServer === false && (
              <span style={{ color: '#f59e0b', fontSize: '11px' }}>
                Server compiler unavailable — use Recompile after
                setting up pdflatex, or Open in Overleaf
              </span>
            )}
          </div>

          {/* Compile error */}
          {compileError && (
            <div style={{
              padding: '10px 14px',
              background: '#450a0a',
              borderBottom: '1px solid #7f1d1d',
              color: '#fca5a5',
              fontSize: '12px',
              fontFamily: 'monospace',
              whiteSpace: 'pre-wrap',
              maxHeight: '120px',
              overflowY: 'auto',
            }}>
              <strong>Compile error:</strong>
              <br />
              {compileError}
            </div>
          )}

          {/* PDF iframe or placeholder */}
          {pdfUrl ? (
            <iframe
              ref={iframeRef}
              src={pdfUrl}
              style={{
                flex: 1,
                border: 'none',
                background: 'white',
              }}
              title="PDF Preview"
            />
          ) : (
            <div style={{
              flex: 1,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              flexDirection: 'column',
              gap: '20px',
              padding: '32px',
              color: '#475569',
            }}>
              {isCompiling ? (
                <>
                  <svg width="32" height="32" viewBox="0 0 24 24"
                    fill="none" stroke="#16a34a" strokeWidth="2"
                    style={{ animation: 'spin 1s linear infinite' }}>
                    <path d="M12 2v4M12 18v4M4.93 4.93l2.83 2.83M16.24 16.24l2.83 2.83M2 12h4M18 12h4M4.93 19.07l2.83-2.83M16.24 7.76l2.83-2.83"/>
                  </svg>
                  <p style={{ fontSize: '14px', textAlign: 'center' }}>
                    Compiling LaTeX...
                  </p>
                </>
              ) : (
                <>
                  {/* Preview of LaTeX structure */}
                  <div style={{
                    background: 'white',
                    borderRadius: '4px',
                    padding: '32px 40px',
                    maxWidth: '460px',
                    width: '100%',
                    boxShadow: '0 4px 32px rgba(0,0,0,0.4)',
                    color: '#1a1a1a',
                    fontSize: '10px',
                    lineHeight: '1.6',
                    fontFamily: 'serif',
                  }}>
                    <div style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      marginBottom: '4px',
                    }}>
                      <strong style={{ fontSize: '14px' }}>
                        {resumeData?.contact?.full_name || 'Your Name'}
                      </strong>
                      <span style={{ fontSize: '10px', color: '#555' }}>
                        {(resumeData?.contact as any)?.location || ''}
                      </span>
                    </div>
                    <div style={{
                      borderBottom: '1px solid #999',
                      paddingBottom: '6px',
                      marginBottom: '8px',
                      fontSize: '9px',
                      color: '#333',
                    }}>
                      {[
                        resumeData?.contact?.phone,
                        resumeData?.contact?.email,
                        resumeData?.contact?.linkedin,
                      ].filter(Boolean).join('   ')}
                    </div>
                    {['ABOUT ME','EDUCATION','SKILLS','EXPERIENCE','PROJECTS'].map(sec => (
                      <div key={sec} style={{ marginBottom: '8px' }}>
                        <div style={{
                          fontWeight: 700,
                          fontSize: '9px',
                          textTransform: 'uppercase',
                          letterSpacing: '0.5px',
                          borderBottom: '0.5px solid #333',
                          paddingBottom: '2px',
                          marginBottom: '4px',
                        }}>
                          {sec}
                        </div>
                        <div style={{
                          height: '20px',
                          background: '#f0f0f0',
                          borderRadius: '2px',
                          opacity: 0.6,
                        }}/>
                      </div>
                    ))}
                  </div>

                  <div style={{ textAlign: 'center', maxWidth: '340px' }}>
                    <p style={{ fontSize: '13px', marginBottom: '16px', color: '#64748b' }}>
                      Your LaTeX is ready on the left.
                      Click <strong style={{ color: '#4ade80' }}>Recompile</strong> to
                      see a live PDF here, or
                      click <strong style={{ color: '#4f9a5e' }}>Open in Overleaf</strong> to
                      edit and compile online for free.
                    </p>
                    <div style={{ display: 'flex', gap: '10px', justifyContent: 'center' }}>
                      <button
                        onClick={compileLatex}
                        disabled={isCompiling || isLoadingLatex}
                        style={{
                          padding: '8px 20px',
                          background: '#16a34a',
                          color: 'white',
                          border: 'none',
                          borderRadius: '6px',
                          fontSize: '13px',
                          fontWeight: 600,
                          cursor: 'pointer',
                        }}
                      >
                        Recompile
                      </button>
                      <button
                        onClick={openInOverleaf}
                        style={{
                          padding: '8px 20px',
                          background: '#4f9a5e',
                          color: 'white',
                          border: 'none',
                          borderRadius: '6px',
                          fontSize: '13px',
                          fontWeight: 600,
                          cursor: 'pointer',
                        }}
                      >
                        Open in Overleaf
                      </button>
                    </div>
                  </div>
                </>
              )}
            </div>
          )}
        </div>
      </div>

      <style>{`
        @keyframes spin {
          from { transform: rotate(0deg); }
          to   { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  )
}
