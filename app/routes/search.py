from fastapi import APIRouter, Depends
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Article
from app.db.session import get_session

router = APIRouter(prefix="/search")


@router.get("/")
async def search_articles(query: str, limit: int = 10, session: AsyncSession = Depends(get_session)):
    pattern = f"%{query}%"
    stmt = select(Article).where(
        or_(Article.title.ilike(pattern), Article.excerpt.ilike(pattern), Article.summary.ilike(pattern))
    ).order_by(Article.published_at.desc()).limit(limit)
    result = await session.execute(stmt)
    articles = result.scalars().all()
    return {"query": query, "results": [
        {
            "id": article.id,
            "title": article.title,
            "url": article.url,
            "published_at": article.published_at,
            "source_id": article.source_id,
            "excerpt": article.excerpt,
            "summary": article.summary,
        }
        for article in articles
    ]}
