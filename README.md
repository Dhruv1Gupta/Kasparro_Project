# Kasparro Resume Screening Pipeline

A small, defensive Python pipeline for screening resume PDFs. It ingests PDFs, extracts candidate fields, applies hard eligibility rules, computes a deterministic score, optionally enriches public GitHub data, and optionally asks an LLM for advisory project classification.

## Design principles

- **Fail closed for eligibility:** Python evidence and AI/agentic evidence are hard requirements.
- **Deterministic scoring:** the 100-point score is calculated by code; the LLM never decides the final score.
- **LLM as witness, code as judge:** the LLM output is optional/advisory and is isolated behind `llm_adapter.py`.
- **Field-level fault isolation:** one malformed field does not discard the rest of a candidate.
- **GitHub cap:** public GitHub enrichment contributes at most 10 points.

## Run

```bash
python -m pip install -r requirements.txt
python main.py --resumes resumes --output output/results.json
```

Put PDF resumes in `resumes/`.

## Test

```bash
pytest -q
```

## Optional LLM

Set `LLM_PROVIDER=openai` or `LLM_PROVIDER=anthropic` and the matching API key. If no provider is configured, the pipeline still works using deterministic extraction, eligibility and scoring.

## Scoring model

| Category | Max |
|---|---:|
| Python evidence | 20 |
| AI/agentic evidence | 20 |
| Skills | 15 |
| Projects | 25 |
| Experience evidence | 10 |
| GitHub | 10 |
| **Total** | **100** |

The GitHub score is capped at 10. Parse errors can introduce a small bounded penalty. The exact scoring constants live in `src/config.py` so they can be changed without rewriting the pipeline.

## Failure handling

Malformed PDFs are recorded as ingest errors and do not crash the batch. Extraction functions are isolated per field. GitHub failures return zero enrichment points rather than blocking the pipeline. LLM failures are recorded and do not change deterministic eligibility or scoring.
