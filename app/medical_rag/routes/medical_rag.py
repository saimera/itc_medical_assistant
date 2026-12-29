from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.medical_rag.routes.chat_router import router as chat_router
from app.medical_rag.routes.admin.dashboard_router import router as dashboard_router

app = FastAPI(title="ITC RAG API")
app.include_router(chat_router)
app.include_router(dashboard_router)


PROJECT_ROOT = Path(__file__).resolve().parents[3]
TEMPLATES_DIR = PROJECT_ROOT / "templates"
STATIC_DIR = PROJECT_ROOT / "static"


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def serve_frontend():
    return FileResponse(TEMPLATES_DIR / "index.html")


# Serve the separate admin dashboard page.
@app.get("/admin/dashboard", include_in_schema=False)
def serve_admin_dashboard():
    return FileResponse(TEMPLATES_DIR / "admin" / "dashboard.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")