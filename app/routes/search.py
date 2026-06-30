from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.services.feedback_service import get_user_preferences
from app.services.semantic_search import search_articles

router = APIRouter(prefix="/search")


@router.get("/")
async def search_articles_route(
    query: str,
    limit: int = 10,
    user_id: int | None = None,
    session: AsyncSession = Depends(get_session),
):
    user_preferences = await get_user_preferences(session, user_id) if user_id else None
    results = await search_articles(session, query, limit=limit, user_preferences=user_preferences)
    return {"query": query, "results": results}
