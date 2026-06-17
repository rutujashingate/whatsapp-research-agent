async def draft_linkedin_post(article: dict) -> str:
    title = article.get("title")
    summary = article.get("summary") or article.get("excerpt", "")
    return (
        f"Here is a simple LinkedIn post draft:\n\n"
        f"{title}\n\n"
        f"This update matters because it shows where AI tools are heading.\n\n"
        f"The clearer work tends to win.\n\n"
        f"For developers, the useful part is the product direction more than the model."
    )


async def draft_blog(article: dict) -> str:
    title = article.get("title")
    summary = article.get("summary") or article.get("excerpt", "")
    return (
        f"Title: {title}\n\n"
        f"Intro:\nA short note on why this update matters.\n\n"
        f"What happened:\n{summary[:240]}\n\n"
        f"Why it matters:\nIt gives a useful signal about the direction of AI and tech products.\n\n"
        f"My take:\nSimple updates like this matter when they point to real product decisions.\n\n"
        f"What builders can learn:\nFocus on practical, easy-to-use features rather than hype.\n\n"
        f"Conclusion:\nThis is worth paying attention to if you want to stay grounded in AI product work."
    )
