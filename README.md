# Doc-to-SQL — Invoice Extraction & Arithmetic Audit Pipeline

An end-to-end AI data pipeline and web dashboard that ingests unstructured invoice documents (PDF, PNG, JPG, or DOCX), extracts strict schema-validated JSON via the Google Gemini API, audits line-item arithmetic, and persists records to SQLite.

![Doc-to-SQL Dashboard](docs/screenshots/dashboard%201.png)

## Why I Built This
Manual invoice entry is error-prone and expensive, and raw LLM outputs can't be trusted directly inside a relational database. This project pairs **structured LLM outputs (Pydantic)** with **deterministic Python validation** so hallucinations and math discrepancies are caught before entering SQL storage.

## Architecture
```text
Upload (PDF / Image / DOCX)
        │
        ▼
FastAPI (POST /extract)
        │
        ▼
Gemini API (gemini-3.5-flash-lite) + Pydantic Schema (Invoice, LineItem)
        │
        ▼
Deterministic Auditor (validator.py)
  • qty × unit_price == line_total
  • sum(line_totals) == subtotal
  • subtotal + tax_amount == total_amount  (0.01 tolerance)
        │
        ▼
SQLite (invoices + line_items with foreign key constraints)
        │
        ▼
Web UI (static/index.html) & REST API (GET /invoices, /docs)
```

## Key Features
- **Strict Structured Extraction:** Enforces typed `Invoice` and `LineItem` Pydantic models on Gemini JSON responses.
- **Multi-Format Ingestion:** Handles PDFs and images natively via bytes, and parses `.docx` tables/paragraphs via `python-docx`.
- **Automated Math Auditing:** Flags line-item, subtotal, and total mismatches beyond a `0.01` rounding tolerance instead of silently saving bad data.
- **Relational Persistence:** SQLite schema with foreign key enforcement (`PRAGMA foreign_keys = ON`) and parameterized queries.
- **Interactive Dashboard:** Dark-mode frontend (`static/index.html`) with drag-and-drop upload, live KPI strip, searchable ledger, expandable line items, and raw JSON toggle.

![Doc-to-SQL Audit View](docs/screenshots/dashboard%202.png)

## Tech Stack
- **Backend:** Python, FastAPI, Uvicorn, Pydantic
- **AI Extraction:** Google GenAI SDK (`gemini-3.5-flash-lite`)
- **Database:** SQLite (`sqlite3`)
- **Document Parsing:** `python-docx`
- **Frontend:** Vanilla HTML/CSS/JavaScript (served directly by FastAPI)

## Quickstart
1. **Clone the repository**
   ```bash
   git clone [https://github.com/AshXt/doc-to-sql-extractor.git](https://github.com/AshXt/doc-to-sql-extractor.git)
   cd doc-to-sql-extractor
   ```
2. **Set up virtual environment & install dependencies**
   ```bash
   python -m venv venv
   venv\Scripts\activate      # On macOS/Linux: source venv/bin/activate
   pip install -r requirements.txt
   ```
3. **Configure environment variables**
   Copy `.env.example` to `.env` and add your key:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```
4. **Run the server**
   ```bash
   uvicorn app.main:app --reload
   ```
5. **Open in browser**
   - Web Dashboard: `http://127.0.0.1:8000/`
   - Swagger API Docs: `http://127.0.0.1:8000/docs`

## API Endpoints
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/extract` | Upload a PDF, image, or `.docx` invoice to extract, audit, and store. |
| `GET` | `/invoices` | Retrieve all saved invoices with nested `line_items` and audit flags. |
| `GET` | `/` | Serve the interactive web dashboard. |
| `GET` | `/docs` | Interactive OpenAPI (Swagger) documentation. |
