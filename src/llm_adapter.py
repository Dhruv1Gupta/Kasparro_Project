import json
import os
from typing import Any


class LLMAdapter:
    """Small provider-neutral adapter. LLM output is advisory; scoring stays deterministic."""

    def __init__(self, provider: str = 'none', model: str = ''):
        self.provider = provider.lower()
        self.model = model

    def evaluate_project(self, project_text: str) -> dict[str, Any]:
        if self.provider in {'none', ''}:
            return {'used': False, 'result': None, 'error': None}
        try:
            if self.provider == 'openai':
                from openai import OpenAI
                client = OpenAI(api_key=os.environ['OPENAI_API_KEY'])
                prompt = (
                    'Classify this project description. Return JSON only with keys '
                    'ai_evidence (boolean), tools (array of strings), confidence (0..1).\n\n'
                    + project_text
                )
                response = client.chat.completions.create(
                    model=self.model, messages=[{'role': 'user', 'content': prompt}], temperature=0
                )
                content = response.choices[0].message.content or '{}'
                return {'used': True, 'result': json.loads(content), 'error': None}
            if self.provider == 'anthropic':
                from anthropic import Anthropic
                client = Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'])
                response = client.messages.create(
                    model=self.model, max_tokens=300,
                    messages=[{'role': 'user', 'content': (
                        'Return JSON only with keys ai_evidence (boolean), tools (array of strings), '
                        'confidence (0..1).\n\n' + project_text)}]
                )
                content = response.content[0].text if response.content else '{}'
                return {'used': True, 'result': json.loads(content), 'error': None}
            return {'used': False, 'result': None, 'error': f'Unsupported provider: {self.provider}'}
        except Exception as exc:
            return {'used': True, 'result': None, 'error': str(exc)}
