import re
from dataclasses import dataclass, field

@dataclass
class Candidate:
    file_name: str
    raw_text: str
    name: str | None = None
    email: str | None = None
    github_url: str | None = None
    skills: list[str] = field(default_factory=list)
    projects: list[str] = field(default_factory=list)
    parse_errors: list[str] = field(default_factory=list)

_SECTION_HEADINGS = {
    'summary', 'profile', 'objective', 'education', 'experience', 'work experience',
    'employment', 'projects', 'project', 'skills', 'technical skills', 'certifications',
    'achievements', 'awards', 'interests', 'hobbies', 'publications',
}


def _heading(value: str) -> str:
    return re.sub(r'[^a-z ]', '', value.lower()).strip()


def _section_lines(text: str, target: set[str]) -> list[str]:
    lines = text.splitlines()
    active = False
    out = []
    for line in lines:
        stripped = line.strip()
        h = _heading(stripped)
        if h in target:
            active = True
            continue
        if active and h in _SECTION_HEADINGS and h not in target:
            break
        if active:
            out.append(line)
    return out


def extract_email(text: str) -> str | None:
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b', text)
    return match.group(0) if match else None


def extract_github_url(text: str) -> str | None:
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    match = re.search(r'https?://(?:www\.)?github\.com/[A-Za-z0-9_.-]+/?', text, re.I)
    if not match:
        match = re.search(r'(?<!\w)(?:www\.)?github\.com/[A-Za-z0-9_.-]+/?', text, re.I)
    return ('https://' + match.group(0) if not match.group(0).lower().startswith('http') else match.group(0)).rstrip('/') if match else None


def extract_name(text: str, file_name: str) -> str | None:
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    for line in text.splitlines():
        value = line.strip()
        if value:
            # Avoid treating a lone contact line or heading as a name.
            if '@' in value or re.match(r'^(resume|curriculum vitae|cv)$', value, re.I):
                continue
            return value
    stem = re.sub(r'[_-]+', ' ', file_name.rsplit('/', 1)[-1].rsplit('.', 1)[0]).strip()
    return stem or None


def extract_skills_section(text: str) -> list[str]:
    lines = _section_lines(text, {'skills', 'technical skills'})
    skills = []
    for line in lines:
        for part in re.split(r'[,;|•]+', line):
            value = re.sub(r'^[-*\s]+', '', part).strip()
            if value:
                skills.append(value)
    return list(dict.fromkeys(skills))


# Matches lines like "Jul 2026 - Aug 2026", "May 2025 – Present", "2023 - 2024"
_DATE_LINE = re.compile(
    r'^\s*(?:[A-Za-z]{3,9}\.?\s+)?\d{4}\s*[-–—]\s*'
    r'(?:(?:[A-Za-z]{3,9}\.?\s+)?\d{4}|present|current)\s*$',
    re.IGNORECASE,
)


def extract_projects_section(text: str) -> list[str]:
    """Split the Projects section into per-project blocks.

    Primary signal: a date-range line (e.g. "Jul 2026 - Aug 2026") almost
    always marks the second line of a new project entry (title, then dates),
    since resumes commonly omit blank lines between consecutive projects
    when converted from PDF. Blank lines are still treated as a fallback
    boundary for resumes that do use them.
    """
    lines = _section_lines(text, {'projects', 'project'})
    blocks, current = [], []
    prev_was_title_candidate = False

    for line in lines:
        value = line.strip()

        if not value:
            if current:
                blocks.append('\n'.join(current))
                current = []
            prev_was_title_candidate = False
            continue

        is_date_line = bool(_DATE_LINE.match(value))

        # A date line following a short, non-date line 2+ lines into the
        # current block signals "title line, then dates" = a new project
        # started one line ago. Pull that title line into a new block.
        if is_date_line and prev_was_title_candidate and len(current) >= 2:
            title_line = current.pop()
            if current:
                blocks.append('\n'.join(current))
            current = [title_line, value]
        else:
            current.append(value)

        # A line is a plausible "next title" if it's short and isn't itself a date line
        prev_was_title_candidate = (not is_date_line) and len(value) <= 60

    if current:
        blocks.append('\n'.join(current))
    return blocks


def extract_candidate(file_name: str, raw_text: str) -> Candidate:
    candidate = Candidate(file_name=file_name, raw_text=raw_text)
    for field_name, fn, default in [
        ('name', extract_name, None), ('email', extract_email, None),
        ('github_url', extract_github_url, None), ('skills', extract_skills_section, []),
        ('projects', extract_projects_section, []),
    ]:
        try:
            setattr(candidate, field_name, fn(raw_text, file_name) if field_name == 'name' else fn(raw_text))
        except Exception as exc:
            setattr(candidate, field_name, default)
            candidate.parse_errors.append(f'{field_name}: {exc}')
    return candidate