import os

# Scoring weights. Keep deterministic scoring separate from LLM judgments.
AI_AGENT_POINTS = 40
PYTHON_BACKEND_POINTS = 30
CLOUD_FULLSTACK_POINTS = 15
ENGINEERING_DEPTH_POINTS = 5
GITHUB_POINTS = 10
TOTAL_POINTS = 100

MIN_SCORE = int(os.getenv('MIN_SCORE', '60'))
REQUIRE_PYTHON = True
REQUIRE_AI_AGENT = True

LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'none').lower()
LLM_MODEL = os.getenv('LLM_MODEL', 'claude-3-5-sonnet-latest')
ANTHROPIC_API_KEY_ENV = 'ANTHROPIC_API_KEY'
OPENAI_API_KEY_ENV = 'OPENAI_API_KEY'
GITHUB_TOKEN_ENV = 'GITHUB_TOKEN'

SUPPORTED_EXTENSIONS = {'.pdf'}
PYTHON_TERMS = {'python', 'django', 'fastapi', 'flask', 'pandas', 'numpy', 'pytest'}
AI_TERMS = {
    'llm', 'genai', 'generative ai', 'openai', 'anthropic', 'gemini', 'claude',
    'langchain', 'langgraph', 'llamaindex', 'llama index', 'google adk',
    'rag', 'retrieval augmented generation',
    'agent', 'agents', 'agentic', 'tool calling', 'function calling',
    'multi-agent', 'multi agent',
    'prompt engineering', 'embedding', 'embeddings', 'vector database', 'vector db',
    'vector search', 'evaluation pipeline',
}
AMBIGUOUS_AI_TERMS = {'agent', 'agents'}
AI_CONTEXT_TERMS = {
    'llm', 'ai', 'genai', 'generative ai', 'openai', 'anthropic', 'gemini', 'claude',
    'langchain', 'langgraph', 'llamaindex', 'rag', 'gpt', 'agentic', 'multi-agent',
    'tool calling', 'function calling', 'autonomous',
}