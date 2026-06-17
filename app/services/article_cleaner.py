from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode


def normalize_url(url: str) -> str:
    parsed = urlparse(url)
    query = urlencode([(k, v) for k, v in parse_qsl(parsed.query) if k.lower() not in ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"]])
    cleaned = parsed._replace(query=query)
    return urlunparse(cleaned)


def get_canonical_url(raw_html: str) -> str | None:
    return None


def normalize_title(title: str) -> str:
    return title.strip() if title else ""
