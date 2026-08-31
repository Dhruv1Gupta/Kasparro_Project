from src.extract import Candidate
from src.scoring import score_candidate


def test_score_is_bounded_and_github_is_capped():
    c = Candidate(
        'a.pdf',
        'Python FastAPI LLM agent RAG',
        skills=['Python', 'FastAPI', 'React', 'PostgreSQL', 'Git'],
        projects=['Project one', 'Project two', 'Project three'],
    )
    result = score_candidate(c, github_points=100)
    assert 0 <= result['total'] <= 100
    assert result['breakdown']['github'] == 10


def test_parse_errors_create_penalty():
    c = Candidate('a.pdf', 'Python LLM', parse_errors=['email: bad', 'github_url: bad'])
    result = score_candidate(c)
    assert result['penalties']['parse_errors'] == 4


def test_shallow_ai_project_is_penalized():
    c = Candidate(
        'a.pdf',
        'Python developer with LLM experience',
        skills=['Python', 'LLM'],
        projects=['Simple chatbot using OpenAI API'],
    )
    result = score_candidate(c)
    assert result['penalties']['shallow_ai_project'] > 0


def test_real_ai_project_is_not_penalized():
    c = Candidate(
        'a.pdf',
        'Python backend engineer',
        skills=['Python', 'LangGraph'],
        projects=[
            'Built a multi-agent orchestration system using LangGraph with tool '
            'calling, persistent state management, and a retrieval-augmented '
            'generation pipeline over a custom document store. Implemented an '
            'evaluation harness to measure agent task-completion accuracy.'
        ],
    )
    result = score_candidate(c)
    assert result['penalties']['shallow_ai_project'] == 0
    assert result['breakdown']['ai_project_depth'] > 20