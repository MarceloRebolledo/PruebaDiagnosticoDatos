import re
from typing import Iterable, List


CAMEL_PARTS_RE = re.compile(r"[A-Z]+(?=[A-Z][a-z]|[0-9]|$)|[A-Z]?[a-z]+|[0-9]+")


def split_identifier(name: str) -> List[str]:
    normalized = re.sub(r"[^A-Za-z0-9_]", " ", name.replace("-", "_"))
    pieces = []

    for chunk in normalized.split():
        for snake_piece in chunk.split("_"):
            if not snake_piece:
                continue
            pieces.extend(CAMEL_PARTS_RE.findall(snake_piece))

    return [piece.lower() for piece in pieces if piece and not piece.isdigit()]


def flatten_identifiers(names: Iterable[str]) -> List[str]:
    words: List[str] = []
    for name in names:
        words.extend(split_identifier(name))
    return words
