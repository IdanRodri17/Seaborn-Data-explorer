# 🚢 Seaborn Web Explorer

A web application for exploring and analyzing the **Titanic dataset** through interactive visualizations, custom data queries, and AI-powered natural language analysis.

Built with **FastAPI**, **pandas**, **matplotlib**, and **OpenAI API**.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## Features

- **5 Predefined Analysis Questions** — Survival rates by sex, class, embarkation port, age distribution, and overall statistics — each with interactive matplotlib visualizations
- **Custom Data Query Builder** — Select columns, filter rows with operators (`==`, `!=`, `>`, `<`, `>=`, `<=`, `contains`), and limit results through an intuitive form interface
- **AI-Powered Analysis** — Ask questions about the dataset in plain English (e.g., *"average fare grouped by passenger class"*) and get instant pandas analysis with auto-generated plots
- **Modular Architecture** — Clean separation with routers, services, and Jinja2 templates following industry best practices
- **Shared Service Layer** — Single instance of each service shared across all routers to avoid redundant dataset loading

---

## Project Structure

```
seaborn-web-explorer/
├── main.py                  # Entry point — connects routers, starts server
├── config.py                # Centralized settings and paths
├── .env                     # API keys (not committed to git)
├── .gitignore               # Files excluded from version control
├── requirements.txt         # Python dependencies
│
├── routers/                 # HTTP routes (Controller layer)
│   ├── __init__.py
│   ├── home.py              # GET /
│   ├── questions.py         # GET /questions, /questions/{id}
│   ├── data.py              # GET /data (with query parameters)
│   └── ai_query.py          # GET /ai
│
├── services/                # Business logic (Model layer)
│   ├── __init__.py
│   ├── shared.py            # Shared service instances (created once)
│   ├── data_service.py      # Loads & manages the Titanic dataset
│   ├── analysis_service.py  # 5 predefined questions + matplotlib plots
│   └── ai_service.py        # OpenAI integration for natural language queries
│
├── templates/               # Jinja2 HTML templates (View layer)
│   ├── base.html            # Shared layout (nav, footer, template inheritance)
│   ├── index.html           # Home page
│   ├── questions.html       # Analysis questions page
│   ├── data.html            # Data query builder page
│   └── ai_query.html        # AI query page
│
├── static/
│   ├── style.css            # Custom CSS (nautical theme)
│   └── plots/               # Auto-generated matplotlib charts
│
└── data/
    └── titanic.csv          # Local dataset backup (fallback)
```

---

## Tech Stack

| Technology | Purpose |
|---|---|
| **FastAPI** | Web framework, routing, serving HTML pages |
| **Jinja2** | HTML template engine with dynamic data |
| **pandas** | Data analysis, filtering, aggregation |
| **matplotlib** | Chart and plot generation |
| **seaborn** | Dataset loading |
| **OpenAI API** | Natural language to structured query translation |
| **python-dotenv** | Environment variable management |

---

## Getting Started

### Prerequisites

- Python 3.10+
- OpenAI API key (for AI feature)

### Installation

1. **Clone the repository:**
```bash
git clone https://github.com/IdanRodri17/seaborn-web-explorer.git
cd seaborn-web-explorer
```

2. **Create a virtual environment:**
```bash
python -m venv .venv
source .venv/bin/activate        # Linux/Mac
.venv\Scripts\activate           # Windows
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables:**

Create a `.env` file in the project root:
```
OPENAI_API_KEY=sk-your-api-key-here
```

5. **Run the application:**
```bash
fastapi dev main.py
```

6. **Open in browser:**
```
http://127.0.0.1:8000
```

---

## Pages

### Home (`/`)
Displays dataset overview — name, row/column count, and available columns displayed as styled badges.

### Analysis Questions (`/questions`)
Five predefined questions with pandas analysis and matplotlib visualizations:

| # | Question | Visualization |
|---|---|---|
| 1 | Overall survival rate | Bar chart |
| 2 | Survival rate by sex | Bar chart |
| 3 | Survival rate by passenger class | Bar chart |
| 4 | Age distribution | Histogram + mean/median lines |
| 5 | Embarkation port counts | Bar chart |

### Get Data (`/data`)
Interactive query builder with:
- Column selection (comma-separated, or leave empty for all columns)
- Row filtering (column + operator + value)
- Supported operators: `==`, `!=`, `>`, `<`, `>=`, `<=`, `contains`
- Row limit control (1–500)
- Error handling for invalid column names and filter values

### AI Query (`/ai`)
Natural language analysis powered by OpenAI:
- User types a question in plain English
- Server sends a structured system prompt (column names + types only — no actual data)
- AI returns JSON instructions (not code!) specifying target column, aggregation, grouping, and plot type
- Server validates all columns and safely executes predefined pandas operations
- Returns result table + auto-generated plot + collapsible JSON details

---

## Architecture & Design Patterns

- **MVC Pattern** — Routers (Controller), Services (Model), Templates (View)
- **Strategy Pattern** — `_handlers` dict maps question IDs to methods instead of if/elif chains
- **Dependency Injection** — Services receive their dependencies via constructor rather than creating them internally
- **Shared Module** — `services/shared.py` creates service instances once and all routers import from it, avoiding redundant dataset loading
- **Defensive Copying** — `get_df()` returns DataFrame copies to protect original data from modification
- **Graceful Degradation** — Dataset loading tries Seaborn first, falls back to local CSV
- **Template Inheritance** — `base.html` provides shared layout, child templates extend it with `{% extends %}`
- **Safe AI Execution** — AI returns structured JSON instructions, never executable code. All column names are validated before execution

---

## Services

| Service | File | Responsibility |
|---|---|---|
| **DataService** | `data_service.py` | Loads Titanic dataset, provides read-only access via `@property`, returns defensive copies |
| **AnalysisService** | `analysis_service.py` | Runs 5 predefined questions with pandas, generates matplotlib plots |
| **AIService** | `ai_service.py` | Sends structured prompts to OpenAI, parses JSON response, executes safe pandas operations |
| **Shared** | `shared.py` | Creates one instance of each service, imported by all routers |

---

## Key Findings from Analysis

- Women survived at **~70%** vs men at **~30%** (women and children first)
- First class passengers survived at **~62%** vs third class at **~33%**
- The average passenger age was **~30 years**
- **Southampton** was the most common embarkation port

---

## Environment Variables

| Variable | Description | Required |
|---|---|---|
| `OPENAI_API_KEY` | OpenAI API key for AI feature | Yes (for AI page) |

---

## API Documentation

FastAPI auto-generates interactive API docs. Once the server is running, visit:
- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

---

## License

This project is open source under the [MIT License](LICENSE).