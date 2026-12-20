"""HTTP-шар сервісу: ендпойнти бронювань, /health і /metrics."""

from fastapi import FastAPI, HTTPException

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemUpdate
from app.observability import event, install, metrics
from app.storage import storage
from app.summary import router as summary_router

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)

install(app)
app.include_router(summary_router)
event("service.start", service=settings.app_name, env=settings.app_env, version=__version__)


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/metrics")
def read_metrics() -> dict:
    """Лічильники запитів з моменту старту процесу."""
    return metrics.snapshot()


@app.get("/items", response_model=list[Item])
def list_items() -> list[Item]:
    return storage.list_all()


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    event("item.created", item_id=item.id)
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.patch("/items/{item_id}", response_model=Item)
def update_item(item_id: int, payload: ItemUpdate) -> Item:
    item = storage.update(item_id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item
