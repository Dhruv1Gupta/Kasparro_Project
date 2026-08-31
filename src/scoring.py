import re
from .config import (
    AI_AGENT_POINTS, CLOUD_FULLSTACK_POINTS, ENGINEERING_DEPTH_POINTS,
    GITHUB_POINTS, MIN_SCORE, PYTHON_BACKEND_POINTS, TOTAL_POINTS,
)
from .extract import Candidate

# Terms scored per category. Kept here (not in config) since they're
# scoring-specific term *groups*, distinct from eligibility's pass/fail terms.
AI_PROJECT_TERMS = [
    'llm', 'genai', 'generative ai', 'agent', 'agentic', 'rag',
    'retrieval augmented generation', 'langchain', 'langgraph', 'llamaindex',
    'embedding', 'vector', 'tool calling', 'function calling',
    'multi-agent', 'orchestration', 'evaluation',
]
# Terms indicating a shallow "API wrapper" project rather than real depth
SHALLOW_AI_MARKERS = ['chatbot using openai api', 'simple chatbot', 'basic chatbot', 'wrapper around']

PYTHON_BACKEND_TERMS = [
    'python', 'django', 'fastapi', 'flask', 'async', 'postgresql', 'postgres', 'redis',
]
CLOUD_FULLSTACK_TERMS = ['gcp', 'aws', 'azure', 'docker', 'kubernetes', 'react', 'next.js', 'deployment']
ENGINEERING_DEPTH_TERMS = ['test', 'pytest', 'unittest', 'architecture', 'cache', 'caching', 'queue', 'concurrency', 'observability']


def _term_in_text(term: str, text: str) -> bool:
    return bool(re.search(r'(?<!\w)' + re.escape(term) + r'(?!\w)', text))


def _score_terms_with_project_boost(terms: list[str], skills_text: str, projects_text: str, max_points: int, per_term: int) -> tuple[int, list[str]]:
    """Score term matches, weighting project-block evidence higher than skills-only mentions.

    A term found only in the skills list scores at half weight — a term found
    inside a project description (i.e. actually used, not just listed) scores
    full weight. This implements the spec's "reward evidence in projects over
    keyword-only skill lists" instruction without an LLM call.
    """
    points = 0
    matched = []
    for term in terms:
        in_projects = _term_in_text(term, projects_text)
        in_skills_only = not in_projects and _term_in_text(term, skills_text)
        if in_projects:
            points += per_term
            matched.append(term)
        elif in_skills_only:
            points += per_term // 2
            matched.append(term)
    return min(max_points, points), matched


def _shallow_project_penalty(projects_text: str, ai_evidence: list[str]) -> int:
    """Deduct points when AI evidence exists but reads like a thin API wrapper.

    Heuristic proxy (see README "If I Had More Time" for the LLM-judged
    upgrade): if AI terms are present but the project text is very short
    (little detail beyond naming the tool) or matches known shallow-project
    phrasing, treat it as a thin wrapper rather than a real system.
    """
    if not ai_evidence:
        return 0
    lower = projects_text.lower()
    if any(marker in lower for marker in SHALLOW_AI_MARKERS):
        return 15
    if ai_evidence and len(projects_text.strip()) < 120:
        return 10
    return 0


def score_candidate(candidate: Candidate, github_points: int = 0) -> dict:
    skills_text = ' '.join(candidate.skills).lower()
    projects_text = '\n'.join(candidate.projects).lower()

    ai, ai_evidence = _score_terms_with_project_boost(
        AI_PROJECT_TERMS, skills_text, projects_text, AI_AGENT_POINTS, per_term=6
    )
    python_backend, py_evidence = _score_terms_with_project_boost(
        PYTHON_BACKEND_TERMS, skills_text, projects_text, PYTHON_BACKEND_POINTS, per_term=6
    )
    cloud_fullstack, cloud_evidence = _score_terms_with_project_boost(
        CLOUD_FULLSTACK_TERMS, skills_text, projects_text, CLOUD_FULLSTACK_POINTS, per_term=4
    )
    engineering_depth, eng_evidence = _score_terms_with_project_boost(
        ENGINEERING_DEPTH_TERMS, skills_text, projects_text, ENGINEERING_DEPTH_POINTS, per_term=2
    )
    github = max(0, min(GITHUB_POINTS, int(github_points)))

    shallow_penalty = _shallow_project_penalty(projects_text, ai_evidence)

    raw = ai + python_backend + cloud_fullstack + engineering_depth + github
    parse_penalty = min(10, 2 * len(candidate.parse_errors)) if candidate.parse_errors else 0
    penalties = shallow_penalty + parse_penalty

    total = max(0, min(TOTAL_POINTS, raw - penalties))
    return {
        'total': total,
        'breakdown': {
            'ai_project_depth': ai,
            'python_backend': python_backend,
            'cloud_fullstack': cloud_fullstack,
            'github': github,
            'engineering_depth': engineering_depth,
        },
        'evidence': {
            'ai_project_depth': ai_evidence,
            'python_backend': py_evidence,
            'cloud_fullstack': cloud_evidence,
            'engineering_depth': eng_evidence,
        },
        'penalties': {
            'shallow_ai_project': shallow_penalty,
            'parse_errors': parse_penalty,
        },
        'pass_score': total >= MIN_SCORE,
    }