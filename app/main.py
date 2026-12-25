import shutil
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.extractor import extract_invoice
from app.validator import validate_invoice
from app.db import init_db, save_invoice, get_all_invoices

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

app = FastAPI(
    title="Doc-to-SQL Invoice Extractor",
    description="Extracts structured invoice data via Gemini, audits arithmetic, and persists to SQLite.",
    version="1.0.0",
)

# Local origins only: "*" would let any website you visit try to read your invoices.
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Ensure database tables exist when the server starts
init_db()


@app.get("/", include_in_schema=False)
def index():
    """Serve the web UI."""
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/extract")
async def extract_and_store(file: UploadFile = File(...)):
    """Upload a PDF, image, or .docx invoice to extract, validate, and save to SQLite."""
    suffix = Path(file.filename or "upload.pdf").suffix
    tmp_path = None

    try:
        # Save the uploaded file temporarily so extract_invoice() can read it by path
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            shutil.copyfileobj(file.file, tmp)
            tmp_path = tmp.name

        invoice = extract_invoice(tmp_path)
        flags = validate_invoice(invoice)
        invoice_id = save_invoice(invoice, flags)

        return {
            "id": invoice_id,
            "is_valid": len(flags) == 0,
            "validation_flags": flags,
            "invoice": invoice.model_dump(),
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        # Always clean up the temp file even if something failed
        if tmp_path and Path(tmp_path).exists():
            Path(tmp_path).unlink()


@app.get("/invoices")
def list_invoices():
    """Return all saved invoices and their line items from SQLite."""
    invoices = get_all_invoices()
    return {"count": len(invoices), "invoices": invoices}
