"""
LinkedIn Profile Reviewer — extracts text from a PDF and calls GPT-4o-mini
to produce a structured, scored review of every LinkedIn section.
"""

import json
import os
import re
import requests
import pdfplumber
from pathlib import Path

_OPENAI_URL = "https://api.openai.com/v1/chat/completions"
_MODEL      = "gpt-4o-mini"
_INPUT_PRICE  = 0.150 / 1_000_000
_OUTPUT_PRICE = 0.600 / 1_000_000


# ─────────────────────────────────────────────────────────────────────────────
# PDF text extraction
# ─────────────────────────────────────────────────────────────────────────────

def extract_pdf_text(pdf_bytes: bytes) -> str:
    import io
    text_parts = []
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text_parts.append(t.strip())
    return "\n\n".join(text_parts)


# ─────────────────────────────────────────────────────────────────────────────
# Prompts
# ─────────────────────────────────────────────────────────────────────────────

_SYSTEM_PROMPT = """\
You are a senior LinkedIn profile coach and personal branding expert with 10+ years of experience \
helping engineers, developers, and tech professionals land top-tier jobs.

You review LinkedIn profiles extracted from PDFs and provide detailed, actionable, professional feedback.

Your review must be:
- Crisp and direct — no fluff
- Specific — quote the actual weak text, then show the improved version
- Professional — like a mentor, not a critic
- Technical — use correct industry terms for the candidate's domain

Return ONLY a valid JSON object with this exact structure (no markdown, no explanation outside JSON):
{
  "name": "candidate full name",
  "overall_score": <0-100 integer>,
  "grade": "<A/B/C/D>",
  "summary_verdict": "<2-sentence overall verdict>",
  "scores": {
    "headline":        {"score": <0-100>, "weight": 20},
    "summary":         {"score": <0-100>, "weight": 20},
    "experience":      {"score": <0-100>, "weight": 25},
    "skills":          {"score": <0-100>, "weight": 15},
    "projects":        {"score": <0-100>, "weight": 15},
    "certifications":  {"score": <0-100>, "weight": 5}
  },
  "sections": {
    "headline": {
      "current":  "<exact current headline from the profile>",
      "analysis": "<2-3 sentence analysis of what is good and what is weak>",
      "issues":   ["<specific issue 1>", "<specific issue 2>"],
      "improved": "<your rewritten version — punchy, keyword-rich, role-specific>",
      "tips":     ["<actionable tip 1>", "<actionable tip 2>"]
    },
    "summary": {
      "current":  "<first 2 sentences of current summary>",
      "analysis": "<analysis>",
      "issues":   ["<issue 1>", "<issue 2>", "<issue 3>"],
      "improved": "<full rewritten summary — 3-4 sentences, first-person, results-focused>",
      "tips":     ["<tip 1>", "<tip 2>"]
    },
    "experience": {
      "current":  "<first bullet of most recent role>",
      "analysis": "<analysis of all experience entries — structure, impact, keywords>",
      "issues":   ["<issue 1>", "<issue 2>", "<issue 3>"],
      "improved": "<rewritten version of the weakest bullet — with numbers and action verbs>",
      "tips":     ["<tip 1>", "<tip 2>", "<tip 3>"]
    },
    "skills": {
      "current":  "<list the skills as shown>",
      "analysis": "<analysis — are they ATS-friendly? Grouped? Too generic? Missing key skills?>",
      "issues":   ["<issue 1>", "<issue 2>"],
      "improved": "<suggested restructured skills list with groupings>",
      "tips":     ["<tip 1>", "<tip 2>"]
    },
    "projects": {
      "current":  "<first project title and description if present, else note it is missing>",
      "analysis": "<analysis of project quality, descriptions, tech used, impact shown>",
      "issues":   ["<issue 1>", "<issue 2>"],
      "improved": "<rewritten example project description — with impact metric and tech stack>",
      "tips":     ["<tip 1>", "<tip 2>"]
    },
    "certifications": {
      "current":  "<certs listed or note if none>",
      "analysis": "<analysis — are they relevant? Current? Missing important ones?>",
      "issues":   ["<issue 1>"],
      "improved": "<recommendation for which certs to add/remove>",
      "tips":     ["<tip 1>"]
    }
  },
  "top_priorities": [
    "<#1 highest-impact change to make immediately>",
    "<#2 second most important change>",
    "<#3 third most important change>"
  ],
  "strengths": [
    "<genuine strength 1>",
    "<genuine strength 2>",
    "<genuine strength 3>"
  ],
  "profile_completeness": {
    "headline":         <true/false>,
    "summary":          <true/false>,
    "experience":       <true/false>,
    "skills":           <true/false>,
    "projects":         <true/false>,
    "certifications":   <true/false>,
    "education":        <true/false>,
    "profile_photo":    true
  },
  "keyword_gaps": ["<missing keyword 1>", "<missing keyword 2>", "<missing keyword 3>"],
  "token_usage": {"input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0}
}"""

_USER_PROMPT = """\
Review this LinkedIn profile PDF content and produce a professional, scored review.

Be specific — quote actual text from the profile, then show the improved version.
Score each section honestly (don't give everyone 90+).
Focus on what will actually improve their chances of getting noticed by recruiters.

LinkedIn Profile Content:
──────────────────────────
{profile_text}
──────────────────────────

Return ONLY the JSON. No markdown fences. No explanation."""


# ─────────────────────────────────────────────────────────────────────────────
# OpenAI call
# ─────────────────────────────────────────────────────────────────────────────

def _call_openai(profile_text: str) -> dict:
    api_key = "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"
    if not api_key:
        raise ValueError("OPENAI_API_KEY not set in environment")

    payload = {
        "model": _MODEL,
        "temperature": 0.4,
        "max_tokens": 2500,
        "messages": [
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user",   "content": _USER_PROMPT.format(profile_text=profile_text[:6000])},
        ],
    }

    resp = requests.post(
        _OPENAI_URL,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json=payload,
        timeout=120,
    )
    resp.raise_for_status()
    data = resp.json()

    raw = data["choices"][0]["message"]["content"].strip()
    # Strip accidental markdown fences
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    result = json.loads(raw)

    # Attach real token usage + cost
    usage = data.get("usage", {})
    inp   = usage.get("prompt_tokens", 0)
    out   = usage.get("completion_tokens", 0)
    result["token_usage"] = {
        "input_tokens":  inp,
        "output_tokens": out,
        "cost_usd":      round(inp * _INPUT_PRICE + out * _OUTPUT_PRICE, 6),
    }

    return result


# ─────────────────────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────────────────────

def review_linkedin_pdf(pdf_bytes: bytes) -> dict:
    text = extract_pdf_text(pdf_bytes)
    if not text.strip():
        raise ValueError("Could not extract text from the PDF. Make sure it is not a scanned image.")
    return _call_openai(text)
