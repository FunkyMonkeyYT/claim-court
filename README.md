# ClaimCourt

**The Claim Court** is an Adversarial Misinformation & Economic Incentive Simulator built for **SDG 16.10** (Peace, Justice & Strong Institutions), styled as an authentic print broadsheet front page.

## Architecture

- **Backend (`/backend`):** Python 3.11+ with FastAPI, Uvicorn, Pydantic v2, and the official `google-genai` SDK (`gemini-3.5-flash-lite` with `thinking_level=LOW`).
  - `POST /api/trial/open/stream` — Streams all 3 adversarial columns + Claim Decomposition + 3-Hop Viral Mutation Chronicle progressively via Server-Sent Events (`text/event-stream`).
  - `POST /api/trial/open` — Non-streaming fallback endpoint.
  - `POST /api/trial/cross-examine` — Direct courtroom Q&A with any of the 3 columnists.
  - `POST /api/trial/verdict` — Presiding Judge's Official Opinion with calibrated multi-tier verdicts.
- **Frontend (`/frontend`):** React (Vite) + TypeScript + Tailwind CSS + Lucide React.

---

## Local Development

### 1. Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# Edit backend/.env and set GEMINI_API_KEY=<your-key>
uvicorn main:app --reload --port 8000
```

### 2. Frontend
```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api/*` requests to `http://127.0.0.1:8000` automatically when `VITE_API_URL` is unset.

---

## Safe GitHub Push Checklist

Before committing and pushing:
1. Confirm `.gitignore` excludes `.env`, `.env.*`, `venv/`, `.venv/`, `__pycache__/`, and `node_modules/` while keeping `backend/.env.example` and `frontend/.env.example`.
2. Run `git status` and verify `backend/.env` is **not** listed as untracked or staged.

---

## Deployment

### 1. Deploy Backend to Render
You can deploy automatically with the included [`render.yaml`](./render.yaml) Blueprint, or configure a **Web Service** manually in Render:
- **Root Directory:** `backend`
- **Runtime:** Python 3
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
- **Health Check Path:** `/api/health`
- **Environment Variables:**
  - `GEMINI_API_KEY` = `<your Gemini API key>`
  - `DEMO_MODE` = `false`
  - `ALLOWED_ORIGINS` = `https://your-vercel-app.vercel.app` (or `*` initially, then lock down to your Vercel URL)

Copy the resulting Render URL (e.g. `https://claimcourt-api.onrender.com`).

### 2. Deploy Frontend to Vercel
Import the repository in Vercel and configure:
- **Root Directory:** `frontend`
- **Framework Preset:** `Vite`
- **Build Command:** `npm run build`
- **Output Directory:** `dist`
- **Environment Variables:**
  - `VITE_API_URL` = `https://claimcourt-api.onrender.com` (no trailing slash)

Once deployed, update `ALLOWED_ORIGINS` on Render to your live Vercel domain (e.g. `https://claimcourt.vercel.app`) for strict CORS enforcement.
