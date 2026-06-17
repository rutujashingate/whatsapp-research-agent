from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Article
from app.db.session import get_session

router = APIRouter(prefix="/articles")


@router.get("/today")
async def get_today_articles(limit: int = 10, session: AsyncSession = Depends(get_session)):
    since = datetime.utcnow() - timedelta(days=1)
    stmt = select(Article).where(Article.published_at >= since).order_by(Article.published_at.desc()).limit(limit)
    result = await session.execute(stmt)
    articles = result.scalars().all()
    return {"articles": [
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
