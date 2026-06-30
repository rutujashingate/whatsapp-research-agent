from __future__ import annotations

from collections import defaultdict
import re

from app.services.vector_utils import embed_text, cosine_similarity, tokenize


def _cluster_key(article: dict) -> str:
    company = (article.get("company") or "").strip().lower()
    topic = (article.get("topic") or "").strip().lower()
    source_name = (article.get("source_name") or "").strip().lower()

    if company:
        return f"company:{company}"
    if topic:
        return f"topic:{topic}"
    if source_name:
        return f"source:{source_name}"

    title = article.get("title") or ""
    tokens = tokenize(title)
    if tokens:
        return f"title:{' '.join(tokens[:3])}"
    return "uncategorized"


def _cluster_title(key: str, items: list[dict]) -> str:
    first_item = items[0]
    if first_item.get("company"):
        return f"{first_item['company']} updates"
    if first_item.get("topic"):
        return str(first_item["topic"])

    title = first_item.get("title") or "Related coverage"
    return re.sub(r"\s+", " ", title).strip()


def _cluster_summary(items: list[dict]) -> str:
    titles = [item.get("title") for item in items[:3] if item.get("title")]
    if not titles:
        return "No summary available."
    return "Related items: " + "; ".join(titles)


def build_story_clusters(articles: list[dict]) -> list[dict]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for article in articles:
        grouped[_cluster_key(article)].append(article)

    clusters = []
    for key, items in grouped.items():
        if not items:
            continue

        # Use the first item as the representative for a lightweight similarity signal.
        representative = items[0]
        representative_embedding = embed_text(
            " ".join(
                part
                for part in [
                    representative.get("title"),
                    representative.get("summary"),
                    representative.get("excerpt"),
                    " ".join(representative.get("tags", []) or []),
                ]
                if part
            )
        )

        for item in items:
            item_embedding = embed_text(
                " ".join(
                    part
                    for part in [
                        item.get("title"),
                        item.get("summary"),
                        item.get("excerpt"),
                        " ".join(item.get("tags", []) or []),
                    ]
                    if part
                )
            )
            item["cluster_similarity"] = round(cosine_similarity(representative_embedding, item_embedding), 3)

        clusters.append(
            {
                "cluster_key": key,
                "title": _cluster_title(key, items),
                "company": representative.get("company"),
                "topic": representative.get("topic"),
                "cluster_summary": _cluster_summary(items),
                "items": items,
            }
        )

    clusters.sort(key=lambda cluster: len(cluster["items"]), reverse=True)
    return clusters
