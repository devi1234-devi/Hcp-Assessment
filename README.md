# 💊 AI-First CRM – HCP Module (Log Interaction Screen)

A pharmaceutical field-rep CRM with an AI-powered **Log Interaction Screen**, supporting both a **structured form** and a **conversational chat interface** backed by a **LangGraph ReAct agent** running on **Groq (gemma2-9b-it)**.

---

## 📁 Project Structure

```
crm-hcp-module/
├── backend/                   # Python FastAPI + LangGraph
│   ├── main.py                # App entry point, seed data
│   ├── config.py              # Settings (env vars)
│   ├── database.py            # SQLAlchemy engine + session
│   ├── models.py              # ORM: HCP, Interaction, FollowUp, Material
│   ├── schemas.py             # Pydantic request/response models
│   ├── requirements.txt
│   ├── .env.example
│   ├── agent/
│   │   ├── graph.py           # LangGraph StateGraph (ReAct agent)
│   │   └── tools.py           # All 5 LangGraph tools
│   └── routers/
│       ├── interactions.py    # REST CRUD for HCPs, Interactions, FollowUps, Materials
│       └── chat.py            # POST /api/chat → agent
└── frontend/                  # React + Redux
    ├── public/index.html      # Google Inter font loaded here
    └── src/
        ├── App.js             # Root – Provider + split layout
        ├── api.js             # Axios API client
        ├── store/
        │   ├── index.js
        │   └── slices/
        │       ├── interactionSlice.js   # HCPs, form, interactions state
        │       └── chatSlice.js          # Chat messages + agent state
        ├── pages/
        │   └── LogInteractionPage.jsx   # Tab: Log New / History
        ├── components/
        │   ├── LogInteractionForm.jsx   # Structured form UI
        │   ├── ChatPanel.jsx            # AI assistant sidebar
        │   └── InteractionHistory.jsx  # Past interactions + edit modal
        └── styles/global.css            # Design tokens, all component styles
```

---

## 🧠 LangGraph Agent & Tools

The agent runs as a **ReAct (Reason + Act) graph** compiled with LangGraph's `StateGraph`. The LLM is `gemma2-9b-it` via Groq; for large-context tasks the agent falls back to `llama-3.3-70b-versatile`.

### 5 Tools

| # | Tool | Role |
|---|------|------|
| 1 | **`log_interaction`** | Captures HCP interaction data. If called from the chat path, the LLM automatically extracts `topics`, `sentiment`, `materials`, and `outcomes` from a freeform note (`_extract_entities`), then generates a professional AI summary (`_llm_summarize`). Persists to DB. |
| 2 | **`edit_interaction`** | Modifies any field of an existing interaction by ID. Regenerates the AI summary after edits. |
| 3 | **`get_hcp_profile`** | Retrieves HCP details (specialty, clinic, territory) plus last 5 interactions. Used by the agent to give context-aware responses. |
| 4 | **`schedule_follow_up`** | Creates a follow-up action/reminder (meeting, sample drop, literature send) linked to an HCP and optional interaction. |
| 5 | **`search_materials`** | Full-text searches the materials library (brochures, samples, clinical studies, detail aids) by keyword or product name. |

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Redux Toolkit, Axios |
| Font | Google Inter |
| Backend | Python 3.11+, FastAPI |
| AI Agent | LangGraph (StateGraph, ReAct) |
| LLM | Groq — `gemma2-9b-it` (primary), `llama-3.3-70b-versatile` (large context) |
| Database | SQLite (dev) / PostgreSQL (prod) via SQLAlchemy |

---

## 🚀 Running the Project

### Prerequisites
- Python 3.11+
- Node.js 18+
- A Groq API key from https://console.groq.com

---

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create your .env from the template
cp .env.example .env
# Edit .env and set your GROQ_API_KEY
# For dev: DATABASE_URL=sqlite:///./crm_hcp.db   (default, no extra setup)
# For prod: DATABASE_URL=postgresql://user:pass@localhost:5432/crm_hcp

python main.py
# → API live at http://localhost:8000
# → Swagger docs at http://localhost:8000/docs
```

The server **auto-creates tables** and **seeds demo HCPs + materials** on first startup.

---

### Frontend

```bash
cd frontend
npm start
# → UI at http://localhost:3000
```

---

## 🖥 Features

### Structured Form (left panel)
- Select HCP from dropdown (seeded with 3 demo HCPs)
- Fill in topics, materials (searchable toggles), samples, sentiment, outcomes
- Submit logs the interaction via REST API
- History tab shows past interactions with AI summary + inline edit modal

### AI Chat (right panel)
- Type a freeform visit note, e.g.:
  > *"Today I met Dr. Smith and discussed Product X efficiency. The sentiment was positive, and I shared the brochures."*
- The LangGraph agent calls `log_interaction` → LLM extracts entities → persists to DB → confirms with AI summary
- Also supports:
  - *"Edit interaction 3 — change sentiment to positive"* → calls `edit_interaction`
  - *"Show me Dr. Patel's profile"* → calls `get_hcp_profile`
  - *"Schedule a follow-up meeting with Dr. Chen next Friday"* → calls `schedule_follow_up`
  - *"What brochures do we have for Product X?"* → calls `search_materials`

---

## 🗄 Database Schema

```
HCP              ← core entity
Interaction      ← FK hcp_id, stores ai_summary, raw_chat_input, JSON arrays
FollowUp         ← FK hcp_id + interaction_id
Material         ← searchable library
```

---

## 📡 API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/hcps` | List all HCPs |
| POST | `/api/hcps` | Create HCP |
| GET | `/api/interactions?hcp_id=` | List interactions |
| POST | `/api/interactions` | Create interaction (form path) |
| PATCH | `/api/interactions/{id}` | Update interaction |
| DELETE | `/api/interactions/{id}` | Delete interaction |
| GET | `/api/materials?q=` | Search materials |
| POST | `/api/follow-ups` | Create follow-up |
| POST | `/api/chat` | Chat → LangGraph agent |
| GET | `/health` | Health check |

---

## 📤 Submission

Submit via: **https://forms.gle/XdvLNBJkbdVDGADM8**
