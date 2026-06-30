from html import unescape
from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode, urljoin

from bs4 import BeautifulSoup


TRACKING_PARAMS = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"}


def normalize_url(url: str | None) -> str:
    if not url:
        return ""
    parsed = urlparse(url.strip())
    query = urlencode([(k, v) for k, v in parse_qsl(parsed.query) if k.lower() not in TRACKING_PARAMS])
    cleaned = parsed._replace(
        scheme=parsed.scheme.lower(),
        netloc=parsed.netloc.lower(),
        query=query,
        fragment="",
    )
    normalized = urlunparse(cleaned)
    return normalized[:-1] if normalized.endswith("/") and len(normalized) > len(f"{cleaned.scheme}://{cleaned.netloc}/") else normalized


def get_canonical_url(raw_html: str) -> str | None:
    if not raw_html:
        return None
    soup = BeautifulSoup(raw_html, "html.parser")
    canonical_tag = soup.find("link", rel=lambda value: value and "canonical" in value.lower())
    if canonical_tag and canonical_tag.get("href"):
        return canonical_tag["href"]
    return None


def normalize_title(title: str) -> str:
    if not title:
        return ""
    cleaned = unescape(title).replace("\n", " ").replace("\r", " ")
    return " ".join(cleaned.split()).strip()


def strip_html(text: str | None) -> str:
    if not text:
        return ""
    soup = BeautifulSoup(text, "html.parser")
    return " ".join(soup.get_text(" ", strip=True).split())


def resolve_url(base_url: str, candidate_url: str | None) -> str:
    if not candidate_url:
        return ""
    return normalize_url(urljoin(base_url, candidate_url))
