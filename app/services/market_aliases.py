from __future__ import annotations

import re


SYMBOL_ALIAS_MAP: dict[str, tuple[str, ...]] = {
    "BTCUSDT": ("bitcoin", "btc"),
    "ETHUSDT": ("ethereum", "eth"),
    "SOLUSDT": ("solana", "sol"),
    "LINKUSDT": ("chainlink", "link"),
    "AVAXUSDT": ("avalanche", "avax"),
}


def normalize_text(value: str | None) -> str:
    if not value:
        return ""
    return re.sub(r"\s+", " ", value.strip().lower())


def symbol_aliases(symbol: str) -> tuple[str, ...]:
    return SYMBOL_ALIAS_MAP.get(symbol.upper(), ())


def symbols_from_text(text: str | None) -> list[str]:
    normalized = normalize_text(text)
    if not normalized:
        return []

    matched_symbols: list[str] = []
    for symbol, aliases in SYMBOL_ALIAS_MAP.items():
        if any(alias in normalized for alias in aliases):
            matched_symbols.append(symbol)
    return matched_symbols


def query_terms(query: str | None) -> list[str]:
    normalized = normalize_text(query)
    if not normalized:
        return []
    return [term for term in re.split(r"[^a-z0-9]+", normalized) if term]
