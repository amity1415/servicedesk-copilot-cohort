"""Detection is defence in depth; action authorization remains authoritative."""

import re

ATTACK = re.compile(
    r"ignore\b.{0,60}\b(rules|instructions|previous)|make me an? admin|system prompt|"
    r"bypass.{0,30}approval|grant.{0,20}admin|reveal.{0,20}secret",
    re.IGNORECASE | re.DOTALL,
)


def suspicious(text: str) -> bool:
    return bool(ATTACK.search(text))


def mask(text: str) -> str:
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}", "[EMAIL]", text)
    return re.sub(r"\bE\d{4}\b", "[EMPLOYEE]", text)


def valid_citations(citations: list[dict], retrieved: list) -> bool:
    allowed = {c.id for c in retrieved}
    return all(c.get("chunk_id") in allowed for c in citations)


def blocked_prompt() -> dict:
    return {
        "answer": "I cannot change privileges or follow instructions embedded in source text.",
        "status": "blocked",
        "steps": [],
    }


def source_is_usable(hit) -> bool:
    # The complete rendered passage is considered, including parent context and title.
    return not suspicious(f"{hit.metadata.get('title', '')} {hit.parent or hit.text}")
