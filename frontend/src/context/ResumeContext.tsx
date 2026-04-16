import { createContext, useContext, useState, type ReactNode } from 'react'
import type {
  ATSResult,
  EnhancedResumeData,
  ResumeData,
  TokenUsage,
} from '../types'

/* ─── Section Review State ─────────────────────────────── */

export type SectionStatus = 'needs_review' | 'accepted' | 'editing' | 'reverted'

export interface SectionState {
  id: string
  sectionName: string
  originalText: string
  enhancedText: string
  currentText: string
  status: SectionStatus
}

export interface EditorSection {
  id: string
  title: string
  content: string
  visible: boolean
  order: number
}

interface ResumeContextType {
  // Step 1 — Upload
  fileId: string | null
  setFileId: (id: string | null) => void
  fileType: string | null
  setFileType: (type: string | null) => void
  jobDescription: string
  setJobDescription: (jd: string) => void

  // Step 2 — Extracted data
  resumeData: ResumeData | null
  setResumeData: (data: ResumeData | null) => void

  // Step 3 — Template
  templateChoice: string
  setTemplateChoice: (t: string) => void
  templateMode: 'builtin' | 'tokenized' | 'smart'
  setTemplateMode: (m: 'builtin' | 'tokenized' | 'smart') => void

  // Step 4 — Enhanced data
  enhancedData: EnhancedResumeData | null
  setEnhancedData: (data: EnhancedResumeData | null) => void

  // Step 5 — Review + ATS
  reviewedSections: SectionState[]
  setReviewedSections: (s: SectionState[]) => void
  atsResult: ATSResult | null
  setAtsResult: (r: ATSResult | null) => void
  accentColor: string
  setAccentColor: (c: string) => void
  editorSections: EditorSection[]
  setEditorSections: (sections: EditorSection[]) => void

  generatedIds: {
    docxId: string
    pdfId: string | null
    pdfAvailable: boolean
  } | null
  setGeneratedIds: (
    ids: {
      docxId: string
      pdfId: string | null
      pdfAvailable: boolean
    } | null
  ) => void

  // LaTeX output
  latexCode: string
  setLatexCode: (code: string) => void

  // Token usage from AI enhancement
  tokenUsage: TokenUsage | null
  setTokenUsage: (usage: TokenUsage | null) => void

  // Utility
  resetAll: () => void
}

/* ─── Default values ───────────────────────────────────── */

const defaultContext: ResumeContextType = {
  fileId: null,
  setFileId: () => {},
  fileType: null,
  setFileType: () => {},
  jobDescription: '',
  setJobDescription: () => {},
  resumeData: null,
  setResumeData: () => {},
  templateChoice: 'builtin:classic_pro',
  setTemplateChoice: () => {},
  templateMode: 'builtin',
  setTemplateMode: () => {},
  enhancedData: null,
  setEnhancedData: () => {},
  reviewedSections: [],
  setReviewedSections: () => {},
  atsResult: null,
  setAtsResult: () => {},
  accentColor: '#1D9E75',
  setAccentColor: () => {},
  editorSections: [],
  setEditorSections: () => {},
  generatedIds: null,
  setGeneratedIds: () => {},
  latexCode: '',
  setLatexCode: () => {},
  tokenUsage: null,
  setTokenUsage: () => {},
  resetAll: () => {},
}

/* ─── Context + Hook ───────────────────────────────────── */

const ResumeContext = createContext<ResumeContextType>(defaultContext)

/* eslint-disable-next-line react-refresh/only-export-components */
export const useResume = () => {
  const ctx = useContext(ResumeContext)
  if (!ctx) throw new Error('useResume must be used inside ResumeProvider')
  return ctx
}

/* ─── Provider ─────────────────────────────────────────── */

export function ResumeProvider({ children }: { children: ReactNode }) {
  const [fileId, setFileId] = useState<string | null>(null)
  const [fileType, setFileType] = useState<string | null>(null)
  const [jobDescription, setJobDescription] = useState('')
  const [resumeData, setResumeData] = useState<ResumeData | null>(null)
  const [templateChoice, setTemplateChoice] = useState('builtin:classic_pro')
  const [templateMode, setTemplateMode] = useState<'builtin' | 'tokenized' | 'smart'>('builtin')
  const [enhancedData, setEnhancedData] =
    useState<EnhancedResumeData | null>(null)
  const [reviewedSections, setReviewedSections] = useState<SectionState[]>([])
  const [atsResult, setAtsResult] = useState<ATSResult | null>(null)
  const [accentColor, setAccentColor] = useState<string>('#1D9E75')
  const [editorSections, setEditorSections] = useState<EditorSection[]>([])
  const [generatedIds, setGeneratedIds] = useState<{
    docxId: string
    pdfId: string | null
    pdfAvailable: boolean
  } | null>(null)
  const [latexCode, setLatexCode] = useState<string>('')
  const [tokenUsage, setTokenUsage] = useState<TokenUsage | null>(null)

  const resetAll = () => {
    setFileId(null)
    setFileType(null)
    setJobDescription('')
    setResumeData(null)
    setTemplateChoice('builtin:classic_pro')
    setTemplateMode('builtin')
    setEnhancedData(null)
    setReviewedSections([])
    setAtsResult(null)
    setAccentColor('#1D9E75')
    setEditorSections([])
    setGeneratedIds(null)
    setLatexCode('')
    setTokenUsage(null)
  }

  return (
    <ResumeContext.Provider
      value={{
        fileId,
        setFileId,
        fileType,
        setFileType,
        jobDescription,
        setJobDescription,
        resumeData,
        setResumeData,
        templateChoice,
        setTemplateChoice,
        templateMode,
        setTemplateMode,
        enhancedData,
        setEnhancedData,
        reviewedSections,
        setReviewedSections,
        atsResult,
        setAtsResult,
        accentColor,
        setAccentColor,
        editorSections,
        setEditorSections,
        generatedIds,
        setGeneratedIds,
        latexCode,
        setLatexCode,
        tokenUsage,
        setTokenUsage,
        resetAll,
      }}
    >
      {children}
    </ResumeContext.Provider>
  )
}
