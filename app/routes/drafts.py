from fastapi import APIRouter, HTTPException

from app.services.writing_assistant import draft_linkedin_post, draft_blog

router = APIRouter(prefix="/drafts")


@router.post("/")
async def create_draft(article_id: int, draft_type: str):
    if draft_type == "linkedin_post":
        result = await draft_linkedin_post({"title": f"Article {article_id}", "summary": ""})
    elif draft_type == "short_blog":
        result = await draft_blog({"title": f"Article {article_id}", "summary": ""})
    else:
        raise HTTPException(status_code=400, detail="Unsupported draft type")

    return {"draft": result}
