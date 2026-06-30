from collections import Counter
import hashlib
import math
import re
from typing import Iterable


TOKEN_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9.+#/_-]*")


def tokenize(text: str | None) -> list[str]:
    if not text:
        return []
    return [token.lower() for token in TOKEN_PATTERN.findall(text)]


def extract_keywords(text: str | None, limit: int = 8) -> list[str]:
    counts = Counter(tokenize(text))
    return [token for token, _ in counts.most_common(limit)]


def embed_text(text: str | None, dimensions: int = 64) -> list[float]:
    vector = [0.0] * dimensions
    tokens = tokenize(text)
    if not tokens:
        return vector

    for token in tokens:
        digest = hashlib.sha1(token.encode("utf-8")).digest()
        index = int.from_bytes(digest[:4], "big") % dimensions
        vector[index] += 1.0 + min(len(token), 12) / 12.0

    norm = math.sqrt(sum(value * value for value in vector)) or 1.0
    return [round(value / norm, 6) for value in vector]


def cosine_similarity(left: Iterable[float] | None, right: Iterable[float] | None) -> float:
    left_values = list(left or [])
    right_values = list(right or [])
    if not left_values or not right_values:
        return 0.0

    length = min(len(left_values), len(right_values))
    if length == 0:
        return 0.0

    dot_product = sum(left_values[index] * right_values[index] for index in range(length))
    left_norm = math.sqrt(sum(value * value for value in left_values[:length]))
    right_norm = math.sqrt(sum(value * value for value in right_values[:length]))
    if not left_norm or not right_norm:
        return 0.0
    return dot_product / (left_norm * right_norm)
