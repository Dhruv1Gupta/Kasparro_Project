# src/eligibility.py
import re
from dataclasses import dataclass

from .config import AI_TERMS, AMBIGUOUS_AI_TERMS, AI_CONTEXT_TERMS, PYTHON_TERMS, REQUIRE_AI_AGENT, REQUIRE_PYTHON
from .extract import Candidate

CONTEXT_WINDOW = 100  # characters on either side to check for a supporting AI term


@dataclass
class EligibilityResult:
    eligible: bool
    python_evidence: list[str]
    ai_agent_evidence: list[str]
    reasons: list[str]


def _find_matches(text: str, term: str) -> list[re.Match]:
    pattern = r'(?<!\w)' + re.escape(term) + r'(?!\w)'
    return list(re.finditer(pattern, text))


def _has_nearby_context(text: str, match: re.Match, context_terms: set[str]) -> bool:
    start = max(0, match.start() - CONTEXT_WINDOW)
    end = min(len(text), match.end() + CONTEXT_WINDOW)
    window = text[start:end]
    return any(
        re.search(r'(?<!\w)' + re.escape(term) + r'(?!\w)', window)
        for term in context_terms
    )


def _evidence(text: str, terms: set[str], ambiguous_terms: set[str] = frozenset(), context_terms: set[str] = frozenset()) -> list[str]:
    lower = text.lower()
    found = []
    for term in sorted(terms):
        matches = _find_matches(lower, term)
        if not matches:
            continue
        if term in ambiguous_terms:
            # only count if an unambiguous AI term appears nearby
            if any(_has_nearby_context(lower, m, context_terms) for m in matches):
                found.append(term)
        else:
            found.append(term)
    return found


def check_eligibility(candidate: Candidate) -> EligibilityResult:
    text = candidate.raw_text
    python = _evidence(text, PYTHON_TERMS)
    ai = _evidence(text, AI_TERMS, AMBIGUOUS_AI_TERMS, AI_CONTEXT_TERMS)
    reasons = []
    eligible = True
    if REQUIRE_PYTHON and not python:
        eligible = False
        reasons.append('No Python evidence found')
    if REQUIRE_AI_AGENT and not ai:
        eligible = False
        reasons.append('No AI/agentic evidence found')
    return EligibilityResult(eligible, python, ai, reasons)