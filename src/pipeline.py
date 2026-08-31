import json
import os
from pathlib import Path

from .config import LLM_MODEL, LLM_PROVIDER
from .eligibility import check_eligibility
from .extract import extract_candidate
from .github_enrich import enrich_github
from .ingest import find_resume_files, read_resume
from .llm_adapter import LLMAdapter
from .scoring import score_candidate


def process_resume(path: Path, llm: LLMAdapter | None = None) -> dict:
    doc = read_resume(path)
    candidate = extract_candidate(doc.file_name, doc.raw_text)
    candidate.parse_errors.extend(doc.ingest_errors)
    eligibility = check_eligibility(candidate)
    github = enrich_github(candidate.github_url, os.getenv('GITHUB_TOKEN'))
    score = score_candidate(candidate, github['points']) if eligibility.eligible else score_candidate(candidate, github['points'])

    llm_result = {'used': False, 'result': None, 'error': None}
    if llm and candidate.projects:
        llm_result = llm.evaluate_project('\n\n'.join(candidate.projects))

    return {
        'file_name': candidate.file_name,
        'name': candidate.name,
        'email': candidate.email,
        'github_url': candidate.github_url,
        'skills': candidate.skills,
        'projects': candidate.projects,
        'eligibility': {
            'eligible': eligibility.eligible,
            'python_evidence': eligibility.python_evidence,
            'ai_agent_evidence': eligibility.ai_agent_evidence,
            'reasons': eligibility.reasons,
        },
        'score': score,
        'github': github,
        'llm': llm_result,
        'parse_errors': candidate.parse_errors,
    }


def run(resumes_dir: str = 'resumes', output_path: str = 'output/results.json') -> list[dict]:
    llm = LLMAdapter(LLM_PROVIDER, LLM_MODEL)
    results = [process_resume(path, llm) for path in find_resume_files(resumes_dir)]
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(results, indent=2), encoding='utf-8')
    return results
