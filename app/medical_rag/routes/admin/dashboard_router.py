from fastapi import APIRouter

from services.admin_dashboard import (
    get_daily_api_usage,
    get_daily_rag_stats,
    get_failed_requests,
    get_ingestion_status,
    get_request_history,
    get_request_trace,
)

router = APIRouter(prefix="/admin/dashboard", tags=["Admin Dashboard"])


@router.get("/stats")
def get_dashboard_stats():
    rag_stats = get_daily_rag_stats()
    api_usage = get_daily_api_usage()

    return {
        **rag_stats,
        "api_usage": api_usage,
    }

@router.get("/document_status")
def get_document_status():
    # Retrieve document names and ingestion statuses.
    return {
        "documents": get_ingestion_status(),
    }

@router.get("/failed_requests")
def get_dashboard_failed_requests():
    return {
        "failed_requests": get_failed_requests(limit=20),
    }


@router.get("/requests/{request_id}/trace")
def get_dashboard_request_trace(request_id: int):
    return {
        "request_id": request_id,
        "trace": get_request_trace(request_id),
    }


@router.get("/history")
def get_dashboard_history():
    return {
        "requests": get_request_history(limit=20),
    }