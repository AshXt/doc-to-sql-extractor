import os
import mimetypes

from dotenv import load_dotenv
from google import genai
from google.genai import types 
from app.schemas import Invoice

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def extract_invoice(file_path: str) -> Invoice:
    """Reads an invoice file (PDF/image), sends it to Gemini, and returns a validated Invoice."""
    mime_type, _ = mimetypes.guess_type(file_path)
    if not mime_type:
        raise ValueError(f"Could not determine file type for: {file_path}")
    with open(file_path, "rb") as f:
        file_bytes = f.read()

    # Prompt telling Gemini what to do
    prompt = (
        "Extract all invoice details and line items accurately from this document. "
        "Do not invent missing values; use 0.0 for tax_amount if none is shown."
    )

    # Call the Gemini API with strict structured JSON output
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[
            types.Part.from_bytes(data=file_bytes, mime_type=mime_type),
            prompt,
        ],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Invoice,
        ),
    )

    # Parse and validate the JSON text straight into an Invoice Pydantic object
    return Invoice.model_validate_json(response.text)