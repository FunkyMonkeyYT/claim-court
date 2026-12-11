# The Claim Court (`ClaimCourt`)

> **Adversarial Misinformation & Economic Incentive Simulator** — built for **UN SDG 16.10** (*Public Access to Information & Protection of Fundamental Freedoms*), styled as an authentic print broadsheet front page.

---

## 💡 What Inspired ClaimCourt

Most fact-checkers reduce complex public debates to a binary **"TRUE / FALSE"** stamp. In practice, the most viral misinformation isn't always fabricated out of thin air—it is **true data stripped of its denominator, timeframe, or second-order incentives**:

- A real **8.2% nominal GDP** print gets framed as booming household purchasing power—ignoring inflation and wage distribution.
- A **20% drop in downtown car entries** gets extrapolated into a guaranteed 40% citywide emissions cut—ignoring perimeter detours (**the Cobra Effect**).
- A **session-level water estimate** for older AI hardware gets multiplied into a per-query crisis claim.

**ClaimCourt** was inspired by **adversarial legal tribunals**, **print broadsheet journalism**, and **incentive economics**. Instead of telling you *what* to think with a single label, it convenes three specialized columnists to argue the record in parallel, lets you cross-examine them from the Public Gallery, and then renders a calibrated Judicial Opinion.

---

## 🎯 Where It Is Used

- **Civic & Media Literacy:** Teaching readers to spot *Nominal vs. Real* traps, *Denominator Tricks*, *Cherry-Picked Timeframes*, and *Per-Query vs. Aggregate* conflation.
- **Policy & Economic Analysis:** Stress-testing proposed taxes, subsidies, and climate pledges for unintended **Cobra Effects** and **Scope-2 / Scope-3** omissions.
- **Newsrooms & Editorial Desks:** Rapidly decomposing viral X/Twitter posts and news articles into verifiable baselines before publishing.
- **Classrooms & Debate Societies:** Demonstrating how to steelman an argument (Column I) before auditing its data (Column II) and tracing its incentives (Column III).

---

## ⚖️ How to Use It (The 4-Stage Courtroom Flow)

### Stage I — Lead Indictment & Docket Filing
- **Submit Any Input:** Paste a **plain-text claim**, an **X/Twitter post URL** (resolved via oEmbed), or a **news/article URL** (parsed cleanly for headline, description, and body text).
  - *Paywall & Bot-Block Guard:* If a site returns HTTP `401`, `403`, or `429` (e.g., paywalled outlets), ClaimCourt returns a clear `422` notice prompting you to paste the headline or key paragraph directly rather than hallucinating from the URL slug.
- **Or Click an Indexed Front-Page Brief:** Test four built-in public misconceptions instantly from the front-page index.

### Stage II — Three-Column Broadsheet Trial (Streamed Live)
All opening briefs stream progressively via Server-Sent Events (`SET TYPE...` → live broadsheet columns), preceded by a **3-Cell Claim Decomposition Ledger** (*Core Assertion*, *Claimed Metric/Timeframe*, *Hidden Assumption*):
1. **Column I • The Advocate (Spin-Doctor):** Steelmans the claim as persuasively as possible and isolates its genuine *Kernel of Truth*.
2. **Column II • The Data Auditor (Skeptic):** Audits baselines, denominators, and timeframes using Google Search grounding. Live retrieved URLs render as clickable citations; ungrounded references are explicitly tagged `[Model Reference — Verify Primary Release]`.
3. **Column III • The Economist (Incentive Tracer):** Analyzes *Cui bono?*—who gains clicks, revenue, or political leverage—and identifies second-order behavioral distortions.
4. **Appendix • Viral Mutation Chronicle:** Shows the 3-hop provenance chain (*Primary Data → Context Stripped → Sensationalized Viral Claim*).

### Stage III — Public Gallery & Jury Bench
- Cast your preliminary ballot (**Plausible**, **Needs Context**, or **Manipulative**).
- Submit direct **cross-examination questions** to Column I, II, or III; answers are appended to the numbered courtroom transcript.

### Stage IV — Presiding Judge's Official Opinion
- Click **RENDER PRESIDING OPINION** to receive:
  - A **Context Integrity Score (`0–100`)**
  - A calibrated **Verdict Classification** (*e.g., `TRUE PREMISE, DISTORTED FRAMING`, `METHODOLOGICAL / SCOPE MISMATCH`, `BENCHMARK SUPPORTED, OUTLIER CLAIM UNVERIFIED`, `EMPIRICALLY CONTRADICTED`*)
  - A 3-part **Opinion of the Court**, an **Intellectually Honest Headline Rewrite**, and a **Jury Bench Comparison**
  - A **Copy Archival Clipping** button for clean plain-text export
- Toggle **NIGHT EDITION / DAY EDITION** in the dateline bar for broadsheet dark or light mode.

---

## 🛠️ Tech Stack & Resilience Architecture

- **Frontend (`/frontend`):** React, TypeScript, Vite, Tailwind CSS, Lucide React (`UnifrakturMaguntia`, `Playfair Display`, `Newsreader`, `JetBrains Mono`).
- **Backend (`/backend`):** Python 3.11+, FastAPI, Uvicorn, Pydantic v2, `httpx`, `beautifulsoup4`, `google-genai`, and `openai`.
- **Primary AI & Token Discipline:** `gemini-3.5-flash-lite` with `thinking_level=LOW` (`include_thoughts=False`) and lean `max_output_tokens` across all stages.
- **Automatic Gemini-to-DeepSeek Failover:** If Gemini returns `429 RESOURCE_EXHAUSTED` or `503`, ClaimCourt activates a **60-second in-memory cooldown** and routes remaining calls to an OpenAI-compatible fallback (`FALLBACK_BASE_URL`, `FALLBACK_API_KEY`, `FALLBACK_MODEL`), displaying `ENGINE: GEMINI` or `ENGINE: DEEPSEEK` on the docket.
- **Instant Cache & Demo Fallback:** Preset briefs and repeated queries return instantaneously from memory; if `DEMO_MODE=true` or no API keys are configured, pre-computed rulings ensure the app never crashes.

---

## 🚀 Local Setup

### 1. Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Edit `backend/.env` with your own keys (never commit `.env` to Git):
```env
GEMINI_API_KEY=your_key_here
DEMO_MODE=false
ALLOWED_ORIGINS=*

# Optional OpenRouter / DeepSeek failover
FALLBACK_BASE_URL=https://openrouter.ai/api/v1
FALLBACK_API_KEY=your_fallback_key_here
FALLBACK_MODEL=deepseek/deepseek-chat
```

Start the API server:
```powershell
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

## ☁️ Deployment (Render + Vercel)

### Backend on Render
Deploy using the included [`render.yaml`](./render.yaml) Blueprint or create a **Web Service** with:
- **Root Directory:** `backend`
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
- **Health Check Path:** `/api/health`
- **Environment Variables:** `GEMINI_API_KEY`, `DEMO_MODE=false`, `ALLOWED_ORIGINS=https://your-app.vercel.app`, and optionally `FALLBACK_BASE_URL`, `FALLBACK_API_KEY`, `FALLBACK_MODEL`.

### Frontend on Vercel
Import the repository in Vercel with:
- **Root Directory:** `frontend`
- **Framework Preset:** `Vite`
- **Build Command:** `npm run build`
- **Output Directory:** `dist`
- **Environment Variable:** `VITE_API_URL=https://your-render-service.onrender.com` *(no trailing slash)*

---

## 🔒 Security & Secret Hygiene
- `.gitignore` excludes `.env`, `.env.*`, `venv/`, `.venv/`, `__pycache__/`, `node_modules/`, and `dist/` while keeping `.env.example` templates.
- Verify `git status` before pushing to confirm no `.env` file is staged.
