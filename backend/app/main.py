
import os
import re
from pathlib import Path

import joblib
import fitz
from docx import Document
from PIL import Image
from io import BytesIO

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


# =========================
# CONFIGURATION
# =========================

ROOT_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = ROOT_DIR / "models" / "verityai_job_model.joblib"

MAX_FILE_SIZE = 8 * 1024 * 1024  # 8 MB

app = FastAPI(
    title="Verify AI",
    description="AI-powered job information analysis",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================
# LOAD TRAINED MODEL
# =========================

model = None

if MODEL_PATH.exists():
    model = joblib.load(MODEL_PATH)


# =========================
# MANUAL INPUT SCHEMA
# =========================

class ManualAnalysis(BaseModel):
    company_name: str = ""
    job_title: str = ""
    company_profile: str = ""
    job_description: str = ""
    requirements: str = ""
    benefits: str = ""
    location: str = ""
    salary: str = ""
    email: str = ""
    website: str = ""


# =========================
# TEXT EXTRACTION
# =========================

def extract_pdf(data: bytes) -> str:
    text = []

    with fitz.open(stream=data, filetype="pdf") as pdf:
        for page in pdf[:20]:
            text.append(page.get_text())

    return "\n".join(text)


def extract_docx(data: bytes) -> str:
    document = Document(BytesIO(data))

    paragraphs = [p.text for p in document.paragraphs]

    for table in document.tables:
        for row in table.rows:
            paragraphs.append(
                " | ".join(cell.text for cell in row.cells)
            )

    return "\n".join(paragraphs)


def extract_image(data: bytes) -> str:
    try:
        import easyocr
    except ImportError:
        raise HTTPException(
            status_code=500,
            detail="OCR library is missing. Install EasyOCR."
        )

    image = Image.open(BytesIO(data)).convert("RGB")

    reader = easyocr.Reader(["en"], gpu=False)
    result = reader.readtext(image, detail=0)

    return "\n".join(result)


def extract_text(filename: str, data: bytes) -> str:
    ext = Path(filename).suffix.lower()

    if ext == ".pdf":
        return extract_pdf(data)

    if ext == ".docx":
        return extract_docx(data)

    if ext == ".txt":
        return data.decode("utf-8", errors="ignore")

    if ext in [".jpg", ".jpeg", ".png"]:
        return extract_image(data)

    raise HTTPException(
        status_code=400,
        detail="Unsupported file format. Upload PDF, DOCX, TXT, JPG or PNG."
    )


# =========================
# SUSPICIOUS INDICATORS
# =========================

def detect_indicators(text: str):
    indicators = []
    lower = text.lower()

    patterns = {
        "Urgent payment request": [
            r"registration fee",
            r"training fee",
            r"processing fee",
            r"pay.*fee",
            r"deposit.*money"
        ],
        "Unrealistic reward or salary claims": [
            r"earn .* per day",
            r"guaranteed income",
            r"unlimited earning",
            r"no experience.*high salary"
        ],
        "Urgent recruitment language": [
            r"immediate joining",
            r"apply immediately",
            r"limited vacancies",
            r"urgent hiring"
        ],
        "Sensitive information request": [
            r"send.*bank details",
            r"share.*otp",
            r"credit card details"
        ]
    }

    for category, regex_list in patterns.items():
        matched = any(re.search(pattern, lower) for pattern in regex_list)

        if matched:
            indicators.append(category)

    return indicators


# =========================
# ML PREDICTION
# =========================

def analyze_text(text: str):
    if model is None:
        raise HTTPException(
            status_code=500,
            detail="ML model not found. Train the model first."
        )

    if not text or len(text.strip()) < 20:
        raise HTTPException(
            status_code=400,
            detail="Please provide more information for analysis."
        )

    prediction = int(model.predict([text])[0])

    if prediction == 1:
        label = "Suspicious"
        description = "The ML model detected patterns associated with fraudulent job postings."
    else:
        label = "Likely Genuine"
        description = "The ML model did not detect strong fraudulent patterns in the provided text."

    indicators = detect_indicators(text)

    return {
        "prediction": prediction,
        "label": label,
        "description": description,
        "indicators": indicators,
        "indicator_count": len(indicators),
        "analyzed_characters": len(text),
        "disclaimer": (
            "This prediction is based on job-posting patterns in the training data. "
            "It does not independently verify the legal existence or legitimacy of a company."
        )
    }


# =========================
# API ROUTES
# =========================

@app.get("/")
def home():
    return {
        "project": "Verify AI",
        "status": "running",
        "model_loaded": model is not None
    }


@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "model_loaded": model is not None
    }


@app.post("/api/analyze/manual")
def analyze_manual(data: ManualAnalysis):
    text = " ".join([
        data.company_name,
        data.job_title,
        data.company_profile,
        data.job_description,
        data.requirements,
        data.benefits,
        data.location,
        data.salary,
        data.email,
        data.website
    ])

    result = analyze_text(text)

    result["company_name"] = data.company_name
    result["job_title"] = data.job_title
    result["source"] = "manual"

    return result


@app.post("/api/analyze/upload")
async def analyze_upload(file: UploadFile = File(...)):
    filename = file.filename or "upload"

    allowed_extensions = {
        ".pdf", ".docx", ".txt", ".jpg", ".jpeg", ".png"
    }

    ext = Path(filename).suffix.lower()

    if ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type."
        )

    data = await file.read(MAX_FILE_SIZE + 1)

    if len(data) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File exceeds the 8 MB limit."
        )

    text = extract_text(filename, data)

    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable text was found in this file."
        )

    result = analyze_text(text)

    result["filename"] = filename
    result["source"] = "upload"
    result["extracted_text_preview"] = text[:1500]

    return result
