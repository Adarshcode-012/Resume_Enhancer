/**
 * API client — Axios instance pointing to FastAPI backend.
 */
import axios, { AxiosError } from "axios";
import type {
  UploadResponse,
  ExtractRequest,
  ResumeData,
  EnhanceRequest,
  EnhanceResponse,
  ATSRequest,
  ATSResult,
  GenerateRequest,
} from "../types";

// Determine backend URL based on environment
const getBackendURL = () => {
  // In development: Vite dev server with proxy (5173) routes /api to backend (8001)
  // In production: Direct backend URL via environment variable or fallback
  if (import.meta.env.DEV) {
    // Development: use Vite proxy at root
    return "";
  }
  // Production: use explicit backend URL from env or fallback to empty string
  return import.meta.env.VITE_API_URL || "";
};

const api = axios.create({
  baseURL: getBackendURL(),
  timeout: 300_000, // 5 minutes for AI enhancement operations
  maxContentLength: 50 * 1024 * 1024, // 50 MB
  maxBodyLength: 50 * 1024 * 1024,   // 50 MB
});

// Attach JWT token if present
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("upstride_token");
    if (token) config.headers["Authorization"] = `Bearer ${token}`;
    console.log(`[AXIOS] ${config.method?.toUpperCase()} ${config.baseURL}${config.url}`);
    return config;
  },
  (error) => {
    console.error("[AXIOS] Request error:", error);
    return Promise.reject(error);
  }
);

api.interceptors.response.use(
  (response) => {
    console.log(`[AXIOS] Response: ${response.status} from ${response.config.url}`);
    return response;
  },
  (error) => {
    const status = error.response?.status || 'no response';
    const url = error.config?.url || 'unknown';
    console.error(`[AXIOS] Response error: ${status} from ${url}`);
    
    // Log detailed error info for 422 Unprocessable Content
    if (error.response?.status === 422) {
      console.error('[AXIOS] 422 Validation Error Details:', error.response.data);
    }
    
    return Promise.reject(error);
  }
);

function extractErrorMessage(error: unknown): string {
  if (error instanceof AxiosError) {
    // Log the actual error internally for debugging
    console.error("API Error Details:", error);
    
    // Network error - backend not reachable
    if (!error.response) {
      return "Unable to connect to the server. Please check your internet connection and try again.";
    }
    
    // HTTP error response - DO NOT forward backend details to user
    return "Something went wrong. Please try again.";
  }
  if (error instanceof Error) {
    console.error("Client Error:", error);
    return "Something went wrong. Please try again.";
  }
  return "An unexpected error occurred. Please try again.";
}

/** Upload a resume file. */
export async function uploadResume(
  file: File,
  onProgress?: (progress: number) => void
): Promise<UploadResponse> {
  try {
    const formData = new FormData();
    formData.append("file", file);
    const res = await api.post<UploadResponse>("/api/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" },
      onUploadProgress: (progressEvent) => {
        if (onProgress && progressEvent.total) {
          const percentCompleted = Math.round(
            (progressEvent.loaded * 100) / progressEvent.total
          );
          onProgress(percentCompleted);
        }
      },
    });
    return res.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error));
  }
}

/** Extract structured resume data from an uploaded file. */
export async function extractResume(request: ExtractRequest): Promise<ResumeData> {
  try {
    const res = await api.post<ResumeData>("/api/extract", request);
    return res.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error));
  }
}

/** Send structured resume data for AI enhancement. */
export async function enhanceResume(request: EnhanceRequest): Promise<EnhanceResponse> {
  try {
    console.log("[API] POST /api/enhance called with baseURL:", api.defaults.baseURL);
    console.log("[API] Request body keys:", Object.keys(request));
    
    const res = await api.post<EnhanceResponse>("/api/enhance", request);
    
    console.log("[API] POST /api/enhance SUCCESS - status:", res.status);
    return res.data;
  } catch (error) {
    console.error("[API] POST /api/enhance FAILED:", error);
    throw new Error(extractErrorMessage(error));
  }
}

/** Analyze resume against a job description for ATS scoring. */
export async function analyzeATS(request: ATSRequest): Promise<ATSResult> {
  try {
    const res = await api.post<ATSResult>("/api/ats", request);
    return res.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error));
  }
}

/** Generate and download a resume document. */
export async function downloadResume(request: GenerateRequest): Promise<Blob> {
  try {
    const res = await api.post("/api/generate", request, { responseType: "blob" });
    return res.data as Blob;
  } catch (error) {
    throw new Error(extractErrorMessage(error));
  }
}

/** Check if backend is healthy and reachable. */
export async function checkHealth(): Promise<boolean> {
  try {
    await api.get("/health", { timeout: 5000 });
    return true;
  } catch {
    return false;
  }
}

/** Generate LaTeX code from enhanced resume data. */
export async function generateLaTeX(data: {
  enhanced_data: unknown;
  resume_data?: unknown;
}): Promise<string> {
  try {
    const res = await api.post<{ latex_code: string }>("/api/latex", data);
    return res.data.latex_code;
  } catch (error) {
    throw new Error(extractErrorMessage(error));
  }
}

/** Download LaTeX as .tex file. */
export async function downloadLaTeX(data: {
  enhanced_data: unknown;
  resume_data?: unknown;
}): Promise<Blob> {
  try {
    const res = await api.post("/api/latex/download", data, {
      responseType: "blob",
    });
    return res.data as Blob;
  } catch (error) {
    throw new Error(extractErrorMessage(error));
  }
}

/** Compile LaTeX code to PDF. */
export async function compileLatex(latex: string): Promise<Blob> {
  try {
    const res = await api.post<{ pdf_base64: string }>(
      "/api/compile-latex",
      { latex },
      { 
        responseType: "json",
        headers: {
          "Content-Type": "application/json",
        }
      }
    );
    
    // Decode base64 PDF to Blob
    const binaryString = atob(res.data.pdf_base64);
    const bytes = new Uint8Array(binaryString.length);
    for (let i = 0; i < binaryString.length; i++) {
      bytes[i] = binaryString.charCodeAt(i);
    }
    return new Blob([bytes], { type: "application/pdf" });
  } catch (error) {
    throw new Error(extractErrorMessage(error));
  }
}
