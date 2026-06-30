def _article_brief(article: dict) -> str:
    title = article.get("title") or "Untitled update"
    summary = article.get("summary") or article.get("excerpt") or ""
    why_it_matters = article.get("why_it_matters") or ""
    return f"{title}\n{summary[:280]}\n{why_it_matters}".strip()


def _linkedin_variant(article: dict, angle: str) -> str:
    title = article.get("title") or "Untitled update"
    summary = article.get("summary") or article.get("excerpt") or ""
    why_it_matters = article.get("why_it_matters") or "It is worth tracking."
    return (
        f"{title}\n\n"
        f"{summary[:220]}\n\n"
        f"Why it matters: {why_it_matters}\n\n"
        f"{angle}\n\n"
        f"If you're building in this space, this is a signal worth paying attention to."
    )


async def draft_linkedin_post(article: dict, variants: int = 1) -> str:
    angles = [
        "My read: the useful part is the product direction, not the headline.",
        "This looks like a practical shift in how builders will work.",
        "The details matter more than the launch post.",
    ]
    if variants > 1:
        drafts = []
        for index in range(min(variants, 3)):
            drafts.append(f"Version {index + 1}\n\n{_linkedin_variant(article, angles[index])}")
        return "\n\n---\n\n".join(drafts)

    return _linkedin_variant(article, angles[0])


async def draft_blog(article: dict, variants: int = 1) -> str:
    title = article.get("title") or "Untitled update"
    summary = article.get("summary") or article.get("excerpt") or ""
    why_it_matters = article.get("why_it_matters") or "It signals where the product or platform is headed."
    intro = "A simple breakdown of what happened and why it matters."
    body = (
        f"Title: {title}\n\n"
        f"Intro:\n{intro}\n\n"
        f"What happened:\n{summary[:320]}\n\n"
        f"Why it matters:\n{why_it_matters}\n\n"
        f"My take:\nThis is useful because it shows a real product or ecosystem shift.\n\n"
        f"What builders can learn:\nKeep the implementation practical and easy to use.\n\n"
        f"Conclusion:\nThis is worth watching if you care about AI and developer tools."
    )

    if variants > 1:
        return "\n\n".join([f"Version {index + 1}\n\n{body}" for index in range(min(variants, 3))])

    return body
