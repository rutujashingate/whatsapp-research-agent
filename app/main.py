from fastapi import FastAPI

from app.routes.health import router as health_router
from app.routes.whatsapp_webhook import router as whatsapp_router
from app.routes.articles import router as articles_router
from app.routes.alerts import router as alerts_router
from app.routes.search import router as search_router
from app.routes.drafts import router as drafts_router
from app.routes.settings import router as settings_router
from app.routes.users import router as users_router

app = FastAPI(title="WhatsApp News Agent")

app.include_router(health_router)
app.include_router(whatsapp_router)
app.include_router(articles_router)
app.include_router(alerts_router)
app.include_router(search_router)
app.include_router(drafts_router)
app.include_router(settings_router)
app.include_router(users_router)
