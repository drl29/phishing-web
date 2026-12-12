import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .api.schemas import AnalyzeRequest, AnalyzeResponse, FindingOut
from .data.catalogue import SignalCatalogue
from .domain.analyzer import Analyzer

MAX_LENGTH = 10_000

# These origins can call the API from a browser.
# On Render ALLOWED_ORIGINS and default allow Vite dev and preview.
DEFAULT_ORIGINS = "http://localhost:5173,http://localhost:4173"
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("ALLOWED_ORIGINS", DEFAULT_ORIGINS).split(",")
    if origin.strip()
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    catalogue = SignalCatalogue.load()
    app.state.analyzer = Analyzer(catalogue.rules)
    yield


app = FastAPI(title="Phishing web API", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    text = request.text.strip()
    if not text:
        raise HTTPException(status_code=422, detail="El texto está vacío.")
    if len(text) > MAX_LENGTH:
        raise HTTPException(
            status_code=422,
            detail=f"El texto es demasiado largo. El máximo son {MAX_LENGTH} caracteres.",
        )
    result = app.state.analyzer.analyze(text)
    return AnalyzeResponse(
        findings=[
            FindingOut(signal_id=f.signal_id, start=f.start, end=f.end, excerpt=f.excerpt)
            for f in result.findings
        ],
        signals=result.signals,
    )
