from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Article
from app.db.session import get_session
from app.services.writing_assistant import draft_blog, draft_linkedin_post

router = APIRouter(prefix="/drafts")


@router.post("/")
async def create_draft(article_id: int, draft_type: str, session: AsyncSession = Depends(get_session)):
    article = await session.get(Article, article_id)
    if article is None:
        raise HTTPException(status_code=404, detail="Article not found")

    article_payload = {
        "id": article.id,
        "title": article.title,
        "summary": article.summary,
        "excerpt": article.excerpt,
        "why_it_matters": article.why_it_matters,
        "tags": article.tags or [],
        "company": article.company,
        "topic": article.topic,
        "url": article.url,
    }

    if draft_type == "linkedin_post":
        result = await draft_linkedin_post(article_payload)
    elif draft_type == "short_blog":
        result = await draft_blog(article_payload)
    else:
        raise HTTPException(status_code=400, detail="Unsupported draft type")

    return {"draft": result}
