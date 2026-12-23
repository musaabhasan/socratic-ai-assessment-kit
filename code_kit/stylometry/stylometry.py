"""Measurable features of writing style, and how much they vary within one text.

There is deliberately no "same author" score here. Chapter 4 shows why: at the lengths students write, passages
of a single text vary so much that a difference between two short texts says very little about who wrote them.
"""
from __future__ import annotations

import re
from collections import Counter

WORD_RE = re.compile(r"[A-Za-z']+")
SENTENCE_RE = re.compile(r"[.!?]+")
FUNCTION_WORDS = {"a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "from", "if", "in", "is", "it", "of", "on",
                  "or", "that", "the", "this", "to", "was", "were", "with"}


def extract_features(text: str) -> dict[str, float]:
    words = [w.lower() for w in WORD_RE.findall(text)]
    if not words:
        raise ValueError("No words to measure")
    lengths = [len(WORD_RE.findall(s)) for s in SENTENCE_RE.split(text) if WORD_RE.search(s)]
    counts = Counter(words)
    return {
        "mean_sentence_length": sum(lengths) / len(lengths),
        "type_token_ratio": len(counts) / len(words),
        "commas_per_100_words": 100 * text.count(",") / len(words),
        "function_words_per_100_words": 100 * sum(counts[w] for w in FUNCTION_WORDS) / len(words),
    }


def spread(text: str, passage_words: int = 150) -> dict[str, tuple[float, float]]:
    """Lowest and highest value of each feature across consecutive passages of one text."""
    tokens = text.split()
    passages = [" ".join(tokens[i:i + passage_words]) for i in range(0, len(tokens) - passage_words + 1, passage_words)]
    if len(passages) < 2:
        raise ValueError("Text is too short to compare passages")
    rows = [extract_features(p) for p in passages]
    return {name: (min(r[name] for r in rows), max(r[name] for r in rows)) for name in rows[0]}
