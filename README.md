# Project Health Agent

An AI-Powered Automated Project Health Tracking & Reporting application that transforms raw Excel project plans into structured, rule-based health metrics and AI-generated executive presentations.

---

## Problem Statement

Manually tracking project plans across massive Excel sheets is tedious, subjective, and highly prone to human error. Project managers struggle to determine the accurate health status (Red/Amber/Green) of projects when there are hundreds or thousands of tasks. It is difficult to get an objective snapshot of project health, and manually crafting presentation reports takes hours of non-productive time. 

This application automates project health reporting by ingesting plans, mathematically deducing their status, using AI to explain the status, and instantly generating presentation-ready executive reports.

---

## Features

- **Upload Microsoft Project Excel Plans**: Seamlessly ingest raw project files.
- **Rule-Based RAG Scoring**: Deterministic assignment of Red, Amber, or Green statuses.
- **Hierarchical Project Rollups**: Roll up health metrics from tasks to phases to the overall project.
- **AI-generated Executive Explanations**: Translating raw data into business insights.
- **Interactive Dashboard**: A dynamic frontend for analyzing project health.
- **Automatic PowerPoint Generation**: Instantly export a formatted `.pptx` deck.
- **Structured LLM Outputs**: Utilizing Pydantic for rigid JSON responses from Gemini.
- **Graceful Handling of Incomplete Data**: The pipeline accounts for missing fields and dates.

---

## System Architecture

Excel
↓
Frontend
↓
FastAPI
↓
Pipeline
↓
Gemini
↓
Presentation Generator

---

## Project Workflow

The application operates seamlessly from data ingestion to presentation generation:

- **Upload**: The user uploads an Excel project plan via the Streamlit frontend.
- **Schema Adaptation**: The pipeline normalizes raw, unpredictable Excel columns into a standard internal format.
- **Hierarchy Building**: Reconstructs the task relationships (parent/child) across phases and overall milestones.
- **Feature Engineering**: Calculates derived metrics such as task duration, schedule variance, and percentage complete.
- **Rule-Based Scoring**: Evaluates each task against deterministic mathematical rules to assign a health score.
- **Bottom-Up Rollup**: Aggregates the task-level scores bottom-up to deduce the health of phases and the overall project.
- **Summary Generation**: Compiles the calculated metrics into a clean, structured JSON payload.
- **Gemini Explanation**: The LLM processes the metrics to generate executive narratives and actionable recommendations.
- **PowerPoint Generation**: Dynamically builds an in-memory PPTX presentation from the structured data and narratives, streaming it to the user.

---

## Pipeline Explanation

- **`schema.py`**: Normalizes incoming data structures. Exists to handle variations in Excel formats and ensure downstream components have perfectly reliable data.
- **`hierarchy.py`**: Establishes parent-child relationships. Exists because project data is inherently hierarchical, and rollups depend on knowing which tasks belong to which phases.
- **`features.py`**: Extracts and engineers new data points. Exists to calculate necessary scheduling and performance metrics that aren't explicitly provided in the raw data.
- **`scoring.py`**: Applies deterministic RAG scoring rules. Exists because health scoring must be objective, auditable, and rule-based, rather than relying on LLM hallucinations.
- **`rollup.py`**: Aggregates scores bottom-up. Exists to accurately determine the health of parent phases based entirely on the health of their underlying tasks.
- **`summary.py`**: Prepares the final payload. Exists to decouple the complex pipeline structures from the clean JSON expected by the LLM and Frontend layers.

---

## Tech Stack

**Frontend**
- Streamlit

**Backend**
- FastAPI
- Python 3

**AI**
- Google Gemini Pro

**Data Processing**
- Pandas
- Custom Python Pipeline

**Visualization**
- Streamlit

**Presentation**
- `python-pptx`
- `io.BytesIO`

---

## Folder Structure

```text
.
├── Zycus (8).ipynb
├── requirements.txt
├── .env
├── data/
└── project_health_agent/
    ├── frontend/
    │   └── app.py
    └── backend/
        ├── app.py
        ├── pipeline/
        │   ├── app.py
        │   ├── config.py
        │   ├── features.py
        │   ├── hierarchy.py
        │   ├── pipeline.py
        │   ├── rollup.py
        │   ├── schema.py
        │   ├── scoring.py
        │   ├── summary.py
        │   └── utils.py
        ├── routes/
        │   ├── analyze.py
        │   └── presentation.py
        ├── schemas/
        │   ├── analysis.py
        │   └── presentation.py
        ├── services/
        │   ├── llm_service.py
        │   ├── pipeline_service.py
        │   ├── presentation_service.py
        │   ├── prompts.py
        │   └── presentation/
        └── utils/
            └── config.py
```

---

## Design Decisions

- **Why rule-based scoring instead of ML?**: Mathematics and status scoring need to be deterministic, auditable, and 100% accurate. LLMs can hallucinate and are non-deterministic, making them unsuitable for core metric calculation.
- **Why bottom-up rollup?**: Project health is inherently driven by its foundational tasks. A phase is only as healthy as its underlying tasks. Bottom-up ensures accurate, evidence-based reporting.
- **Why FastAPI?**: Offers unmatched speed, async capabilities, and native Pydantic validation for robust API development.
- **Why Streamlit?**: Allows for rapid iteration and deployment of a data-centric interactive UI without the overhead of a full frontend framework.
- **Why Gemini?**: Strong reasoning capabilities and excellent context window for generating accurate, nuanced executive summaries.
- **Why Pydantic structured outputs?**: Ensures the LLM returns data in an exact, predictable JSON schema, avoiding brittle string parsing and formatting errors.
- **Why modular architecture?**: Decoupling the pipeline, LLM, and presentation logic ensures that the system is easily testable, maintainable, and adaptable to future changes.
- **Why BytesIO?**: Allows generating PowerPoint files completely in-memory, avoiding disk I/O bottlenecks and temporary file management, keeping the application stateless and cloud-native.

---

## Installation

```bash
# Clone repository
git clone https://github.com/yourusername/project_health_agent.git
cd project_health_agent

# Create virtual environment
python -m venv .venv

# Activate environment
# On Windows:
.venv\Scripts\activate
# On Mac/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env
touch .env

# Add GEMINI_API_KEY inside .env
echo "GEMINI_API_KEY=your_api_key_here" >> .env

# Run FastAPI Server
uvicorn project_health_agent.backend.app:app --reload

# Run Streamlit Frontend (in a new terminal window)
streamlit run project_health_agent/frontend/app.py
```

---

## API Endpoints

### `POST /analyze`
- **Input**: `multipart/form-data` containing the uploaded Excel project plan file (`file`).
- **Output**: JSON payload containing the structured hierarchical project data, mathematically calculated health metrics, and Gemini-generated executive explanations.

### `POST /generate-presentation`
- **Input**: JSON payload containing the `project_summary` (the parsed output from the `/analyze` endpoint).
- **Output**: Returns a `StreamingResponse` downloading `Executive_Presentation.pptx`.

---
