"""HTTP-шар сервісу: ендпойнти, middleware логування та обробка запитів."""

import logging
import time
import uuid
from typing import Any

from fastapi import FastAPI, HTTPException, Request

from app import __version__
from app.config import settings
from app.logging_config import configure_logger, log_event
from app.metrics import metrics
from app.models import Item, ItemCreate, ItemStatus
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router

logger = configure_logger(settings.log_level)

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)
app.include_router(summary_router)
app.include_router(reports_router)

log_event(
    logger,
    logging.INFO,
    "service.start",
    app_name=settings.app_name,
    app_env=settings.app_env,
)


def _level_for_status(status_code: int) -> int:
    if status_code >= 500:
        return logging.ERROR
    if status_code >= 400:
        return logging.WARNING
    return logging.INFO


@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = uuid.uuid4().hex[:8]
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception as exc:
        duration_ms = round((time.perf_counter() - start) * 1000, 2)
        metrics.record(500, duration_ms)
        log_event(
            logger,
            logging.ERROR,
            "request",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status=500,
            duration_ms=duration_ms,
            error=type(exc).__name__,
        )
        raise

    duration_ms = round((time.perf_counter() - start) * 1000, 2)
    metrics.record(response.status_code, duration_ms)
    log_event(
        logger,
        _level_for_status(response.status_code),
        "request",
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        status=response.status_code,
        duration_ms=duration_ms,
    )
    response.headers["X-Request-ID"] = request_id
    return response


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/metrics")
def get_metrics() -> dict[str, Any]:
    """Метрики запитів і затримок у пам'яті процесу."""
    return metrics.snapshot()


@app.get("/items", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None,
    q: str | None = None,
) -> list[Item]:
    items = storage.list_all()

    if status is not None:
        items = [item for item in items if item.status == status]

    if q:
        search_text = q.casefold()
        items = [item for item in items if search_text in item.title.casefold()]

    return items


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    log_event(logger, logging.INFO, "item.created", item_id=item.id)
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> None:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")
