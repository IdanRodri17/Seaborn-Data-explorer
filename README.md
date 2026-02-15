# 🚢 Seaborn Web Explorer

A web application for exploring and analyzing the **Titanic dataset** through interactive visualizations, custom data queries, and AI-powered natural language analysis.

Built with **FastAPI**, **pandas**, **matplotlib**, and **OpenAI API**.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## Features

- **5 Predefined Analysis Questions** — Survival rates by sex, class, embarkation port, age distribution, and overall statistics — each with interactive matplotlib visualizations
- **Custom Data Query Builder** — Select columns, filter rows with operators (`==`, `!=`, `>`, `<`, `contains`), and limit results through an intuitive form interface
- **AI-Powered Analysis** — Ask questions about the dataset in plain English (e.g., *"average fare grouped by passenger class"*) and get instant pandas analysis with auto-generated plots
- **Modular Architecture** — Clean separation with routers, services, and Jinja2 templates following industry best practices

---

## Project Structure

```
seaborn-web-explorer/
├── main.py                  # Entry point — connects routers, starts server
├── config.py                # Centralized settings and paths
├── .env                     # API keys (not committed to git)
├── requirements.txt         # Python dependencies
│
├── routers/                 # HTTP routes (Controller layer)
│   ├── home.py              # GET /
│   ├── questions.py         # GET /questions, /questions/{id}
│   ├── data.py              # GET /data (with query parameters)
│   └── ai_query.py          # GET /ai
│
├── services/                # Business logic (Model layer)
│   ├── data_service.py      # Loads & manages the Titanic dataset
│   ├── analysis_service.py  # 5 predefined questions + matplotlib plots
│   └── ai_service.py        # OpenAI integration for natural language queries
│
├── templates/               # Jinja2 HTML templates (View layer)
│   ├── base.html            # Shared layout (nav, footer)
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
Displays dataset overview — name, row/column count, and available columns.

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
- Column selection (comma-separated)
- Row filtering (column + operator + value)
- Row limit control
- Error handling for invalid inputs

### AI Query (`/ai`)
Natural language analysis powered by OpenAI:
- User types a question in plain English
- Server sends a structured prompt to OpenAI API
- AI returns JSON instructions (not code!)
- Server safely executes pandas operations
- Returns result table + auto-generated plot

---

## Architecture & Design Patterns

- **MVC Pattern** — Routers (Controller), Services (Model), Templates (View)
- **Strategy Pattern** — `_handlers` dict maps question IDs to methods
- **Dependency Injection** — Services receive their dependencies via constructor
- **Defensive Copying** — `get_df()` returns DataFrame copies to protect original data
- **Graceful Degradation** — Dataset loading tries Seaborn first, falls back to local CSV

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
| `DATASET_NAME` | Dataset to load (default: `titanic`) | No |

---

## License

This project is open source under the [MIT License](LICENSE).