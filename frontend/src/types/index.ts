/* ===== Shared TypeScript types for PolishCV ===== */

/* --- Upload --- */
export interface UploadResponse {
  file_id: string;
  original_name: string;
  file_type: "pdf" | "docx";
}

/* --- Structured Resume Data --- */
export interface ContactInfo {
  full_name: string;
  email: string;
  phone: string;
  linkedin: string;
  github: string;
  portfolio: string;
}

export interface EducationEntry {
  institution: string;
  degree: string;
  cgpa_or_percentage: string;
  year_range: string;
}

export interface ProjectEntry {
  title: string;
  description: string;
  tech_stack: string;
}

export interface ExperienceEntry {
  company: string;
  role: string;
  duration: string;
  description: string;
  tech_stack?: string;
}

export interface ResumeData {
  contact: ContactInfo;
  objective: string;
  education: EducationEntry[];
  skills: string[];
  projects: ProjectEntry[];
  experience: ExperienceEntry[];
  certifications: string[];
  achievements: string[];
  raw_text: string;
  domain: string;
  missing_sections: string[];
}

/* --- Extract --- */
export interface ExtractRequest {
  file_id: string;
  file_type: string;
}

/* --- Enhancement --- */
export interface EnhancedResumeData {
  objective: string;
  skills_formatted: string;
  projects: ProjectEntry[];
  experience: ExperienceEntry[];
  achievements: string[];
}

export interface EnhanceRequest {
  resume_data: ResumeData;
  domain: string;
}

export interface TokenUsage {
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
  cost_usd: number;
}

export interface EnhanceResponse {
  enhanced: EnhancedResumeData;
  original: ResumeData;
  suggestions: string[];
  token_usage: TokenUsage;
}

/* --- ATS --- */
export interface KeywordResult {
  keyword: string;
  status: "found" | "missing";
  found_in_section: string;
}

export interface ATSResult {
  score: number | null;
  total_keywords: number;
  found_count: number;
  missing_count: number;
  keywords: KeywordResult[];
  suggestions: string[];
}

export interface ATSRequest {
  enhanced_resume: EnhancedResumeData;
  job_description: string;
}

/* --- Document Generation --- */
export interface GenerateRequest {
  enhanced_text: string;
  format: "docx" | "pdf";
  filename: string;
}

export interface GeneratedResume {
  docx_id: string;
  pdf_id: string | null;
  pdf_available: boolean;
}

/* --- Shared --- */
export interface ApiError {
  detail: string;
}

export type UploadStatus = "idle" | "uploading" | "success" | "error";
