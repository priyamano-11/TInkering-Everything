"""Compare the two latest file revisions in GitHub's public site-policy repo."""
import difflib
import json
import os
import re
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

REPO = 'github/site-policy'
POLICIES = {
    'privacy': ('General Privacy Statement', 'Policies/privacy-policies/github-general-privacy-statement.md', 'https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement'),
    'terms': ('Terms of Service', 'Policies/github-terms/github-terms-of-service.md', 'https://docs.github.com/en/site-policy/github-terms/github-terms-of-service'),
}
TOPICS = {
    'AI training': r'\b(?:AI|artificial intelligence|machine learning|model training|train(?:ing)? (?:models|AI))\b',
    'Data retention': r'\b(?:retention|retain\w*|delet\w*|eras\w*)\b',
    'Third-party sharing': r'\b(?:third[- ]part(?:y|ies)|affiliates?|subprocessors?|shar(?:e|ing|ed)|disclos\w*)\b',
    'Intellectual property': r'\b(?:copyright|intellectual property|licen[cs]\w*|ownership)\b',
    'User rights': r'\b(?:opt[- ]out|consent|privacy rights|data subject|access rights|withdraw\w*)\b',
    'Dispute resolution': r'\b(?:arbitration|liability|disputes?|jurisdiction|indemnif\w*)\b',
}


def request(url, api=False):
    headers = {'User-Agent': 'Tinkering-Everything-Policy-Monitor'}
    token = os.getenv('GITHUB_TOKEN')
    if api:
        headers['Accept'] = 'application/vnd.github+json'
        if token:
            headers['Authorization'] = f'Bearer {token}'
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return response.read().decode('utf-8')


def body(text):
    # Ignore Markdown front matter and blank lines. Preserve substantive wording.
    text = re.sub(r'\A---\s*\n.*?\n---\s*\n', '', text, count=1, flags=re.S)
    return [' '.join(line.split()) for line in text.splitlines() if line.strip()]


def analyse(before, after):
    old, new = body(before), body(after)
    added, removed = [], []
    for tag, i, j, k, l in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if tag in ('replace', 'delete'):
            removed.extend(old[i:j])
        if tag in ('replace', 'insert'):
            added.extend(new[k:l])
    topics = []
    for label, pattern in TOPICS.items():
        a = sum(bool(re.search(pattern, line, re.I)) for line in added)
        r = sum(bool(re.search(pattern, line, re.I)) for line in removed)
        if a or r:
            topics.append({'topic': label, 'added': a, 'removed': r})
    return {'added_lines': len(added), 'removed_lines': len(removed), 'topics': topics}


def fetch_policy(key, title, path, official):
    url = f'https://api.github.com/repos/{REPO}/commits?' + urlencode({'path': path, 'sha': 'main', 'per_page': 2})
    commits = json.loads(request(url, api=True))
    if not isinstance(commits, list) or len(commits) < 2:
        raise RuntimeError(f'Not enough source revisions for {title}')
    current, previous = commits[:2]
    sha, old_sha = current['sha'], previous['sha']
    raw = f'https://raw.githubusercontent.com/{REPO}'
    before = request(f'{raw}/{old_sha}/{path}')
    after = request(f'{raw}/{sha}/{path}')
    return {'id': key, 'title': title, 'official_url': official,
            'revision_date': current['commit']['committer']['date'],
            'previous_revision_date': previous['commit']['committer']['date'],
            'revision': sha, 'previous_revision': old_sha,
            'evidence_url': f'https://github.com/{REPO}/commit/{sha}',
            'current_url': f'https://github.com/{REPO}/blob/{sha}/{path}',
            'previous_url': f'https://github.com/{REPO}/blob/{old_sha}/{path}',
            **analyse(before, after)}


def main():
    reports = []
    for key, (title, path, official) in POLICIES.items():
        print(f'Checking {title}...')
        report = fetch_policy(key, title, path, official)
        reports.append(report)
        print(f"  Latest source revision: {report['revision_date'][:10]}; {report['added_lines']} added / {report['removed_lines']} removed lines")
    # Write only after both sources succeeded; preserve last successful data on failures.
    output = Path(__file__).resolve().parent / 'policy-data.json'
    payload = {'schema_version': 1, 'source_repository': f'https://github.com/{REPO}', 'policies': reports}
    content = json.dumps(payload, indent=2, ensure_ascii=False) + '\n'
    if output.exists() and output.read_text(encoding='utf-8') == content:
        print('No new source revisions. Existing policy-data.json unchanged.')
        return
    temp = output.with_suffix('.tmp')
    temp.write_text(content, encoding='utf-8')
    temp.replace(output)
    print('Success! policy-data.json updated.')


if __name__ == '__main__':
    main()
