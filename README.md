# PolishCV — AI Resume Enhancement Platform

An AI-powered resume enhancement platform for college students and fresh graduates. Upload your resume, get AI-powered improvements, edit in a live Overleaf-style LaTeX editor, and download in Word or PDF.


https://github.com/user-attachments/assets/dbdd2360-cb21-4500-8ea8-11cb1c1871c4


## Features

- Upload PDF or DOCX resume
- AI enhancement using GPT-4o-mini
- ATS score with keyword gap analysis
- Live LaTeX editor with PDF preview (Overleaf-style)
- Download as Word (.docx) or PDF
- Template switching with live preview
- Job description matching

## Tech Stack

| Layer     | Technology                          |
|-----------|-------------------------------------|
| Frontend  | React 19 + TypeScript + Tailwind + Vite |
| Backend   | FastAPI + Python 3.11               |
| AI        | OpenAI API (gpt-4o-mini)            |
| Parsing   | pdfplumber + python-docx            |
| DOCX      | python-docx                         |
| PDF       | xhtml2pdf                           |

## Local Development

### Prerequisites
- Python 3.11+
- Node.js 18+
- OpenAI API key from https://platform.openai.com/api-keys

### Backend Setup

```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
uvicorn app.main:app --reload --port 8001
```

### Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env.local
# .env.local — leave VITE_API_URL empty for local dev
npm run dev
```

Open http://localhost:5173 in your browser.

## Environment Variables

### Backend (backend/.env)

| Variable         | Required | Default              | Description                    |
|------------------|----------|----------------------|--------------------------------|
| OPENAI_API_KEY   | Yes      | —                    | OpenAI API key                 |
| ALLOWED_ORIGIN   | No       | http://localhost:5173| Frontend URL for CORS          |
| LOG_LEVEL        | No       | INFO                 | DEBUG / INFO / WARNING / ERROR |
| MAX_FILE_SIZE_MB | No       | 5                    | Max upload size in MB          |
| TEMP_DIR         | No       | ./temp               | Temp file directory            |
| DEBUG            | No       | False                | Enable API docs (True in dev)  |

### Frontend (frontend/.env.local)

| Variable     | Required | Default | Description              |
|--------------|----------|---------|--------------------------|
| VITE_API_URL | No       | ""      | Backend URL (prod only)  |

Leave VITE_API_URL empty in development — Vite proxy handles it.

## Deployment

### Backend → Railway

1. Go to https://railway.app and sign in with GitHub
2. New Project → Deploy from GitHub repo
3. Set Root Directory to: `backend`
4. Add environment variables in the Variables tab:
   - OPENAI_API_KEY (required)
   - ALLOWED_ORIGIN = https://your-app.vercel.app
   - LOG_LEVEL = INFO
   - TEMP_DIR = /tmp
   - DEBUG = False
5. Railway auto-deploys from the Procfile

### Frontend → Vercel

1. Go to https://vercel.com and sign in with GitHub
2. Import the repository
3. Add environment variable:
   - VITE_API_URL = https://your-backend.railway.app
4. Deploy — vercel.json handles the rest

## Project Structure

```
PolishCV/
├── frontend/                 # React + TypeScript app
│   ├── src/
│   │   ├── pages/            # Upload, Verify, Editor, etc.
│   │   ├── components/       # Header, SectionPanel, Toolbar
│   │   ├── context/          # ResumeContext (global state)
│   │   ├── services/         # Axios API client
│   │   └── utils/            # buildEditorSections, etc.
│   └── .env.example
├── backend/                  # FastAPI app
│   ├── app/
│   │   ├── routers/          # upload, extract, enhance, generate
│   │   ├── services/         # AI enhancer, resume builder, parser
│   │   ├── models/           # Pydantic schemas
│   │   └── utils/            # Sanitizer, exceptions
│   ├── templates/            # HTML templates for PDF
│   ├── .env.example
│   ├── Procfile              # Railway start command
│   └── requirements.txt
├── vercel.json               # Vercel deployment config
├── .gitignore
└── README.md
```

## API Endpoints

| Method | Path                  | Description                    |
|--------|-----------------------|--------------------------------|
| GET    | /health               | Health check                   |
| POST   | /api/upload           | Upload resume file             |
| POST   | /api/extract          | Extract structured data        |
| POST   | /api/enhance          | AI enhance resume              |
| POST   | /api/ats              | ATS keyword analysis           |
| POST   | /api/generate         | Generate DOCX/PDF              |
| GET    | /api/download/{id}    | Download generated file        |
| POST   | /api/generate-latex   | Generate LaTeX source          |

## Security Notes

- Never commit `.env` files to git
- API keys live only in environment variables
- File uploads validated by MIME type + extension
- Uploaded files use UUID filenames (no original names)
- All temp files deleted after use
- CORS restricted to configured origin only

## License

MIT
