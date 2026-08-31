from src.eligibility import check_eligibility
from src.extract import Candidate


def test_python_and_ai_evidence_is_eligible():
    c = Candidate('a.pdf', 'Python FastAPI project using an LLM agent with tool calling')
    result = check_eligibility(c)
    assert result.eligible is True
    assert 'python' in result.python_evidence
    assert 'agent' in result.ai_agent_evidence


def test_missing_python_is_ineligible():
    c = Candidate('a.pdf', 'React project using an LLM')
    result = check_eligibility(c)
    assert result.eligible is False
    assert 'No Python evidence found' in result.reasons


def test_missing_ai_is_ineligible():
    c = Candidate('a.pdf', 'Python Django project')
    result = check_eligibility(c)
    assert result.eligible is False
    assert 'No AI/agentic evidence found' in result.reasons


def test_ambiguous_agent_without_ai_context_is_not_evidence():
    # "agent" here refers to an insurance agent, not an AI agent — must not
    # count as AI/agentic evidence just because the word "agent" appears.
    c = Candidate(
        'a.pdf',
        'Python developer. Worked as an agent for client insurance claims '
        'processing, handling policy renewals and customer support tickets.',
    )
    result = check_eligibility(c)
    assert 'agent' not in result.ai_agent_evidence
    assert result.eligible is False
    assert 'No AI/agentic evidence found' in result.reasons


def test_agent_with_nearby_ai_context_is_evidence():
    # "agent" here is near "LangGraph" and "tool-calling", so it should be
    # counted as genuine AI/agentic evidence.
    c = Candidate(
        'a.pdf',
        'Python backend engineer. Built a tool-calling agent using LangGraph '
        'for multi-step task orchestration.',
    )
    result = check_eligibility(c)
    assert 'agent' in result.ai_agent_evidence
    assert result.eligible is True