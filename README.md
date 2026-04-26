# ⚡ AI Talent Scout

AI-Powered Talent Scouting & Engagement Agent — Parse job descriptions, discover candidates, simulate recruiter outreach, and rank talent with explainable scoring.

---

## 🏗 Architecture

```
┌──────────────────────────────────────────────────┐
│            Frontend (React + Vite)                │
│  JD Input → Parsed JD → Candidates → Chat → Rank │
└───────────────────┬──────────────────────────────┘
                    │ REST API
┌───────────────────▼──────────────────────────────┐
│              Backend (FastAPI)                    │
│  ┌────────────┐ ┌──────────┐ ┌────────────────┐  │
│  │ JD Parser  │ │ Matcher  │ │ Conversation   │  │
│  │   Agent    │ │  Agent   │ │   Engine       │  │
│  └────────────┘ └──────────┘ └────────────────┘  │
│  ┌────────────┐ ┌──────────┐                     │
│  │  Scoring   │ │ Ranking  │                     │
│  │  Engine    │ │  Engine  │                     │
│  └────────────┘ └──────────┘                     │
└──────────────────────────────────────────────────┘
```

## 📦 Project Structure

```
Decan_AI_Project_Catalyst/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── jd_parser.py           # JD text → structured JSON
│   │   │   ├── candidate_matcher.py   # Candidate discovery & scoring
│   │   │   ├── conversation_engine.py # Simulated outreach dialogues
│   │   │   └── scoring_engine.py      # Interest scoring & ranking
│   │   ├── api/
│   │   │   └── routes.py             # REST endpoints
│   │   ├── core/
│   │   │   └── config.py             # App settings
│   │   ├── schemas/
│   │   │   └── schemas.py            # Pydantic models
│   │   └── main.py                   # FastAPI app
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── api/client.js             # Backend API client
│   │   ├── App.jsx                   # Main React app
│   │   ├── App.css                   # Component styles
│   │   └── index.css                 # Design system
│   ├── index.html
│   └── package.json
└── README.md
```

## 🚀 Quick Start & Installation Instructions

Follow these steps carefully to get the AI Talent Scout running on your local machine.

### Prerequisites
- Python 3.11 or higher
- Node.js 18 or higher

### 1. Backend Setup

The backend is built with FastAPI. It handles parsing, matching, and simulating candidate conversations.

```bash
# 1. Navigate to the backend directory
cd backend

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Create your environment variables file
# Copy .env.example to .env and configure your OPENAI_API_KEY if needed.
# (For demo mode, you can leave it as-is)
cp .env.example .env

# 4. Start the backend server
python -m uvicorn app.main:app --reload --port 8000
```
*The backend will now be running at: `http://localhost:8000`*
*You can view the API documentation at: `http://localhost:8000/docs`*

### 2. Frontend Setup

The frontend is a React application built with Vite.

```bash
# 1. Open a new terminal and navigate to the frontend directory
cd frontend

# 2. Install Node.js dependencies
npm install

# 3. Start the development server
npm run dev

# ⚠️ Note for Windows Users (PowerShell):
# If you get an error about "running scripts is disabled on this system", 
# run this command instead to bypass the execution policy:
# cmd.exe /c "npm install && npm run dev"
```
*The frontend will now be running at: `http://localhost:5173`*

### 3. How to Use the App

- Open **`http://localhost:5173`** in your web browser.
- **Demo Mode**: Click **"Run Quick Demo"** to run a pre-configured pipeline without needing an OpenAI API key. This will instantly show you how the app works.
- **Live Mode**: Paste your own job description into the text area and click **"Discover Talent"**. (Requires `MODE=llm` and a valid `OPENAI_API_KEY` in your backend `.env` file).

---

## 🔄 Pipeline Flow

| Step | Module | Description |
|------|--------|-------------|
| 1 | **JD Parser** | Extracts role, skills, experience, location, tech stack from raw text |
| 2 | **Candidate Discovery** | Generates 5-10 relevant candidate profiles |
| 3 | **Match Scoring** | Computes 0-100 match score with weighted breakdown |
| 4 | **Conversation Engine** | Simulates 3-5 turn recruiter-candidate dialogues |
| 5 | **Interest Scoring** | Scores candidate interest (0-100) from conversation signals |
| 6 | **Final Ranking** | Combined Score = 0.6×Match + 0.4×Interest |

## 📊 Scoring Formula

### Match Score (0-100)
| Factor | Weight |
|--------|--------|
| Skill Overlap | 40% |
| Experience Match | 20% |
| Tech Stack Alignment | 20% |
| Location Fit | 10% |
| Role Similarity | 10% |

### Interest Score (0-100)
| Signal | Points |
|--------|--------|
| Positive engagement | +25-40 |
| Open to opportunities | +20-30 |
| Availability mentioned | +10-20 |
| Passive / hesitant | Reduced |

### Combined Score
```
combined_score = (0.6 × match_score) + (0.4 × interest_score)
```

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | Health check |
| `GET` | `/api/demo` | Run demo pipeline |
| `POST` | `/api/parse-jd` | Parse a job description |
| `POST` | `/api/full-pipeline` | Run complete pipeline |

## 📝 Sample Input

```
Looking for a Python Developer with 3–5 years experience, strong in Django, AWS, 
and REST APIs. Chennai-based or remote India. Experience in ML is a plus.
```

## 📄 Sample Output (Rankings)

| Rank | Name | Match | Interest | Combined |
|------|------|-------|----------|----------|
| 1 | Ananya Sharma | 73 | 100 | 83.8 |
| 2 | Meera Krishnan | 58 | 100 | 74.8 |
| 3 | Sneha Iyer | 62 | 45 | 55.2 |

---

## ⚙️ Configuration

Copy `.env.example` to `.env` and configure:

```env
OPENAI_API_KEY=your-api-key-here  # Leave as-is for demo mode
MODE=demo                          # "demo" or "llm"
```

## 📜 License

MIT
