# SafeComments AI 🛡️

**SafeComments AI** is a full-stack web application designed for content creators to analyze Instagram comment sections using AI. It ingests comment data via CSV uploads, runs each comment through an AI analysis pipeline (Language Detection → Sentiment Analysis → Toxicity Detection → Severity Calculation & Category Derivation), and presents the results in a real-time, interactive dashboard.

---

## 🚀 Features

- **CSV Ingestion & Validation**: Upload comment section CSV files with strict UTF-8 and column checking (`username`, `comment`). Empty rows are dropped automatically.
- **Language Detection**: Identifies English, Hindi (Devanagari script), and Hinglish (Latin-script Hindi code-mixed with English) using custom heuristics + `langdetect`.
- **Multilingual Sentiment Analysis**: Powered by `cardiffnlp/twitter-xlm-roberta-base-sentiment` to classify comments as Positive, Neutral, or Negative with confidence scores.
- **Toxicity Analysis**: Powered by `Detoxify('original')` to measure probabilities across 6 attributes: *toxicity*, *severe_toxicity*, *threat*, *insult*, *obscene*, and *identity_attack*.
- **Deterministic Severity & Category Derivation**:
  - Scores mapped to `safe`, `low`, `medium`, `high`, `critical`.
  - Automatic escalation to `high` if threat score $\ge 0.5$.
  - Category derived from highest scoring sub-attribute above threshold $0.5$.
- **Interactive Dashboard**:
  - **10 Stat Cards**: Total Comments, Positive %, Negative %, Neutral %, Avg Toxicity, Most Toxic Comment Link, Top Category, Threats, Spam, Bullying.
  - **3 Recharts Visualizations**: Sentiment Pie Chart, Category Bar Chart, Toxicity Histogram.
  - **AI Summary Card**: Programmatically generated summary of discussion tone.
- **Filterable & Sortable Comments Table**: Filter by sentiment, severity, category, language, username, or keyword search. Sort by toxicity score, creation date, or username.
- **Background Processing**: Asynchronous background thread processing using `concurrent.futures.ThreadPoolExecutor` with real-time status polling (`GET /posts/{id}/status`).

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| **Frontend** | React, React Router v7, TanStack Query v5, Recharts, Plain CSS (Glassmorphism design system) |
| **Backend** | Flask (Application Factory), Flask-SQLAlchemy, Pydantic v2, Alembic |
| **Database** | MySQL 8.0 |
| **AI Models** | HuggingFace Transformers (`twitter-xlm-roberta-base-sentiment`), `Detoxify` ('original'), `langdetect` |
| **DevOps** | Docker, Docker Compose |
| **Testing** | `pytest` (Backend) |

---

## ⚙️ Environment Variables

Copy `.env.example` to `.env` in the root directory:

```env
# Flask Config
FLASK_ENV=development
SECRET_KEY=dev-secret-key-change-in-production

# MySQL Database Config
DB_USER=safecomments
DB_PASSWORD=safecomments
DB_HOST=mysql
DB_PORT=3306
DB_NAME=safecomments

# AI & Processing
GEMINI_API_KEY=                # Optional Gemini API key for summaries
ANALYSIS_THREAD_POOL_SIZE=2    # Number of background worker threads
MAX_UPLOAD_SIZE_MB=10          # Max upload payload size in MB
TRANSFORMERS_CACHE=/app/.cache/huggingface
```

---

## 🏃 Running the Application (Docker Compose)

Launch the entire stack (MySQL + Flask Backend + React Frontend) with a single command:

```bash
docker compose up --build
```

### Access Points:
- **Frontend Dashboard**: `http://localhost:5173`
- **Backend API**: `http://localhost:5000`
- **Backend Health Check**: `http://localhost:5000/health`
- **MySQL Host Port**: `localhost:3307` (mapped from container 3306)

---

## 🧪 Running Automated Tests

Backend unit & integration tests use `pytest` with an in-memory database:

### Via Docker:
```bash
docker compose exec backend pytest tests/ -v
```

### Locally (with active Python venv):
```bash
cd backend
pytest tests/ -v
```

---

## 📂 Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── api/          # Route handlers (upload, comments, dashboard)
│   │   ├── database/     # SQLAlchemy session & base setup
│   │   ├── models/       # Database ORM models (User, Post, Comment, Analysis)
│   │   ├── schemas/      # Pydantic validation & response models
│   │   ├── services/     # Core business logic (csv_parser, analyzer, sentiment, toxicity, language, severity, report)
│   │   ├── utils/        # Exception handlers, logging
│   │   ├── config.py     # Pydantic Settings
│   │   └── main.py       # Application Factory (`create_app`)
│   ├── alembic/          # Database migrations
│   ├── tests/            # Test suite (parser, upload, analyzer, API)
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── charts/       # SentimentPieChart, CategoryBarChart, ToxicityHistogram
│   │   ├── components/   # FileUpload, FilterBar, CommentsTable, SummaryCard, StatusBadge, Navbar
│   │   ├── hooks/        # TanStack Query custom hooks
│   │   ├── pages/        # HomePage, CommentsPage, DashboardPage
│   │   ├── services/     # API fetch wrapper
│   │   ├── App.jsx
│   │   ├── index.css     # Glassmorphic dark mode CSS design system
│   │   └── main.jsx
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
├── DECISIONS.md          # Architectural assumptions and design decisions
└── README.md
```
