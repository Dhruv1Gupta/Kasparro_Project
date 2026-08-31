import re
from urllib.request import Request, urlopen
import json

from .config import GITHUB_POINTS


def github_username(url: str | None) -> str | None:
    if not url:
        return None
    m = re.search(r'github\.com/([A-Za-z0-9_.-]+)', url, re.I)
    return m.group(1) if m else None


def enrich_github(url: str | None, token: str | None = None) -> dict:
    username = github_username(url)
    if not username:
        return {'points': 0, 'username': None, 'public_repos': 0, 'error': None}
    endpoint = f'https://api.github.com/users/{username}'
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'kasparro-assessment'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    try:
        req = Request(endpoint, headers=headers)
        with urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode('utf-8'))
        repos = int(data.get('public_repos', 0))
        # Simple, explainable cap: 2 points per public repository, max 10.
        points = min(GITHUB_POINTS, repos * 2)
        return {'points': points, 'username': username, 'public_repos': repos, 'error': None}
    except Exception as exc:
        return {'points': 0, 'username': username, 'public_repos': 0, 'error': str(exc)}
