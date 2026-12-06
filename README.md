# ESG Sustainability Intelligence Platform

**Autonomous 12-Agent AI System for ESG Reporting & Compliance** (`BRSR`, `GRI`, `IFRS S1/S2`, `ESRS`, `GHG Protocol`)

Built with **Python 3.12**, **FastAPI**, **LangGraph**, **Google Gemini API (`google-genai`)**, **PyMuPDF / pdfplumber / RapidOCR**, **openpyxl**, **python-docx**, **Playwright**, **BM25 + Semantic Hybrid RAG**, and **SQLite / SQLAlchemy**.

---

## 1. Project Overview

Enterprise sustainability teams review hundreds of heterogeneous PDFs, multi-sheet Excel workbooks, Word memos, scanned tables, and websites while answering 300–1,000+ framework questions. This platform acts as an autonomous digital sustainability analyst with:

- **12 Registered Autonomous Agents** orchestrated via a checkpointed **LangGraph** DAG (`app/agents/graph.py`) and tracked via a **Dynamic Agent Registry** (`app/agents/registry.py`) with Pydantic JSON I/O schemas, tools, live status, retries, cost, tokens, latency, and logs.
- **Universal Document Extraction** (`app/engines/extraction.py`): digital PDFs, image-only scanned PDFs via RapidOCR ONNX, multi-sheet Excel workbooks (including merged cells, formula evaluation, and hidden sheets), and Word `.docx` files, capturing exact page/sheet/cell citations.
- **Web Research & Hybrid RAG** (`app/engines/web_research.py`, `app/engines/rag.py`): `robots.txt`-compliant, rate-limited JS/pagination scraping (Playwright + BeautifulSoup), hybrid BM25 + semantic retrieval with period/company/facility filters, primary vs. secondary source separation, and duplicate evidence detection.
- **Deterministic Calculation Guardrail** (`app/engines/calculation.py`): Scope 1, Scope 2 (location-based & market-based), Scope 3, unit conversions, and intensity KPIs using versioned emission factors (`DEFRA-2024.1`, `EPA-eGRID-2024.2`, `CEA-v19.0`) and SHA-256 computation proofs. **Zero LLM-only math.**
- **Compliance & Conflict Resolution** (`app/engines/compliance.py`, `app/engines/conflict.py`): distinguishes `DISCLOSED`, `MISSING_DISCLOSURE`, `NON_COMPLIANCE`, `NOT_APPLICABLE`, and `CONFLICT_ESCALATED` (`ACTUAL_VS_ESTIMATED`, `PERIOD_MISMATCH`, `BOUNDARY_MISMATCH`, `UNIT_MISMATCH`, `VALUE_DIVERGENCE`). Never silently picks one conflicting value.
- **Observability, Audit Lineage & Crash Recovery**: real-time SSE workflow streaming, per-agent cost/token/latency monitoring, full audit trail (`app/db/schema.sql`), human approval workflow, and **checkpoint resume after agent failure**.

See [docs/architecture.md](docs/architecture.md) for the full Mermaid system architecture and database ER diagrams, and [app/db/schema.sql](app/db/schema.sql) for the complete SQL schema.

---

## 2. The 12 Autonomous Agents

| # | Agent | Role & Key Capabilities |
|---|---|---|
| 0 | `orchestrator` | Initializes state, manages checkpoints, and resumes failed workflows from the exact failed node |
| 1 | `planner` | Decomposes ESG objective into framework scope, materiality topics, and research queries (Gemini) |
| 2 | `document_extraction` | Universal parser for digital/scanned PDFs (RapidOCR), Excel (formulas/merged/hidden sheets), and DOCX |
| 3 | `esg_mapping` | Semantically maps 300–1,000+ questionnaire items without relying on fixed column headers (Gemini) |
| 4 | `research` | Identifies missing disclosure gaps and formulates web verification queries (Gemini) |
| 5 | `web_search` | Discovers authoritative ESG URLs and emission factor sources with retrieval timestamps |
| 6 | `web_scraping` | Scrapes static & JS-rendered paginated sites while enforcing `robots.txt` and per-domain rate limits |
| 7 | `rag` | Hybrid BM25 + cosine retrieval with metadata filters, primary/secondary tagging, and duplicate filtering |
| 8 | `calculation` | Deterministic Scope 1, Scope 2 (location/market), Scope 3, unit conversion, and intensity KPI engine |
| 9 | `verification` | Cross-checks values for period/boundary/unit/actual-vs-estimated conflicts, escalates, verifies citations |
| 10 | `compliance` | Applies applicability & materiality rules to separate missing disclosures from non-compliance findings |
| 11 | `report_generation` | Generates executive Markdown & JSON ESG reports with KPIs, conflicts, and audit lineage (Gemini) |

---

## 3. Environment Variables & Dependencies

### Required & Optional Environment Variables (`.env`)

Copy `.env.example` to `.env`:

| Variable | Required | Default | Description |
|---|---|---|---|
| `GEMINI_API_KEY` | Yes (for live agent runs) | `""` | Google Gemini API key (can also be set via UI `API Settings`) |
| `GEMINI_MODEL` | No | `gemini-3.5-flash-lite` | Gemini model for structured JSON & report synthesis |
| `GEMINI_EMBEDDING_MODEL` | No | `gemini-embedding-001` | Gemini embedding model |
| `DATABASE_URL` | No | `sqlite+aiosqlite:///./data/esg_platform.db` | Async SQLAlchemy DB connection string |
| `WEB_USER_AGENT` | No | `ESGIntelligenceBot/1.0` | User-Agent used for `robots.txt` & scraping |
| `WEB_RATE_LIMIT_SECONDS` | No | `1.0` | Minimum delay between requests to the same domain |
| `WEB_REQUEST_TIMEOUT` | No | `20` | HTTP/Playwright timeout in seconds |

### Core Python Dependencies (`pyproject.toml`)
`fastapi`, `uvicorn[standard]`, `langgraph`, `langchain-core`, `google-genai`, `sqlalchemy`, `aiosqlite`, `pymupdf`, `pdfplumber`, `rapidocr-onnxruntime`, `onnxruntime`, `openpyxl`, `python-docx`, `playwright`, `beautifulsoup4`, `rank-bm25`, `scikit-learn`, `sse-starlette`, `pytest`, `pytest-asyncio`.

---

## 4. Step-by-Step Local Setup & Run Instructions

### Option A: Local Python (using `uv`)

```bash
# 1. Navigate into project directory
cd esg-intelligence-platform

# 2. Create Python 3.12 virtual environment and install dependencies
uv venv --python 3.12 .venv
uv pip install -r pyproject.toml

# 3. Install Playwright Chromium (for JS web scraping)
.venv/Scripts/playwright.exe install chromium   # Windows
# .venv/bin/playwright install chromium         # Linux/macOS

# 4. Configure environment variables
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY (or set it in the Dashboard UI after startup)

# 5. Run unit/integration tests and ground-truth accuracy benchmark
.venv/Scripts/pytest.exe -v

# 6. Start the FastAPI server + Dashboard UI
.venv/Scripts/python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open **http://localhost:8000** in your browser.

### Option B: Docker Deployment

```bash
cp .env.example .env
# Add GEMINI_API_KEY to .env
docker compose up --build -d
```

The platform will be live at **http://localhost:8000** with persistent data stored in `./data`.

---

## 5. Dataset, Stress-Test & Accuracy Scores

### Real Public & Multi-Format Benchmark Suite (`data/public_esg_docs/` & `data/benchmarks/`)
- **Public Corporate Reports**:
  - `google_environmental_2025.pdf` (Google 2025 Environmental Report covering FY 2024 metrics, Pages 98–113 extracted to `google_2025_data_appendix.pdf`)
  - `microsoft_sustainability_2025.pdf` (2025 Microsoft Environmental Sustainability Report)
  - `apple_environmental_2025.pdf` (Apple 2025 Environmental Progress Report)
- **Multi-Format Enterprise Test Fixtures**:
  - `google_2025_p105_106_scanned.pdf`: 200 DPI rasterized image-only PDF (zero text layer) for RapidOCR evaluation
  - `facility_energy_water_2024.xlsx`: Multi-sheet Excel workbook with merged cells, live Excel formulas (`=SUM(...)`, `=C5-C6`), and a hidden sheet (`Preliminary_Estimates_2024`) triggering conflict escalation
  - `esg_governance_assurance_2024.docx`: Word document with governance, assurance, and social disclosures
  - `esg_questionnaire_320.xlsx` / `.json`: **320-question** multi-framework survey (`BRSR`, `GRI`, `IFRS S1/S2`, `ESRS`, `GHG Protocol`) with non-standard column headers
  - `ground_truth.json`: 30 verified ground-truth metrics directly from Google's FY 2024 Environmental Data Tables (Pages 105–110)

### Verified Benchmark Results (`data/reports/benchmark_results.json`)

| Metric | Observed Score | Notes |
|---|---|---|
| **Extraction Accuracy** | **100.0% (30/30)** | Exact match against Google FY 2024 PDF + Excel + DOCX ground truth |
| **Auto-Fill Accuracy** | **100.0%** | Verified on ground-truth questionnaire items |
| **Evidence Coverage** | **100.0%** | Every answered item carries a non-empty page/cell citation |
| **Validation Pass Rate** | **100.0% (7/7)** | Deterministic GHG math, 3 conflict types, and 3 compliance edge cases |
| **Scanned PDF OCR Accuracy** | **46.67%** | Zero-text-layer RapidOCR extraction on rasterized tables |
| **320-Question Stress Test Runtime** | **29.98 s** | Full extraction (PDF+OCR+XLSX+DOCX) + 320-item hybrid RAG indexing |
| **Escalated Conflicts Detected** | **16** | `ACTUAL_VS_ESTIMATED`, `BOUNDARY_MISMATCH`, `PERIOD_MISMATCH`, `UNIT_MISMATCH` |
| **Automated Test Suite (`pytest`)** | **7 / 7 Passed** | `tests/test_engines.py` + `tests/test_api_and_e2e.py` |

---

## 6. Cloud Deployment Guide (Docker)

Deploy the included `Dockerfile` directly to **Render**, **Railway**, **Fly.io**, or **Google Cloud Run**:

1. Push this repository to a public GitHub repository.
2. Create a new Web Service connected to the repo using **Docker** runtime (`Dockerfile`, port `8000`, health check `/api/health`).
3. Set environment variable `GEMINI_API_KEY` in the cloud provider's secret settings.
4. Once deployed, verify `GET https://<your-app-url>/api/health` returns `{"status": "ok", "registered_agents": 12, ...}`.

---

## 7. Demo Video Walkthrough Script

To record the required end-to-end demonstration video:
1. Open the Dashboard UI -> click **API Settings** and enter your `GEMINI_API_KEY`.
2. Click **Load Public ESG Suite** (or upload your own PDF/Excel/DOCX in **Documents & Extraction** and inspect extracted metrics with exact Page/Cell citations).
3. In **Workflows & Live DAG**, select **Simulate Failure: Calculation** and click **Launch 12-Agent Workflow** -> observe live SSE progress stopping cleanly at `calculation`, then click **Resume** to watch checkpoint recovery complete steps 9–12 without re-running steps 1–8.
4. Open **Questionnaire Auto-Fill** to filter 320 questions (`DISCLOSED`, `CONFLICT_ESCALATED`, `NON_COMPLIANCE`, `NOT_APPLICABLE`) and click **Approve** on an answer.
5. Open **Calculations & Conflicts** to show deterministic SHA-256 calculation proofs and resolve an escalated conflict.
6. Open **12-Agent Registry & Scores** and **Reports & Audit Lineage** to show per-agent logs, benchmark scores, generated Markdown report, and full audit history.
