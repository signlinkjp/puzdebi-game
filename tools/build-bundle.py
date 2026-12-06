#!/usr/bin/env python3
"""Assemble and audit the app's www bundle (one offline HTML file inside the WKWebView app).

The app ships `Puzdebi/www/index.html` as a single self-contained page: the game, its
audio, three.js and the 3D bingo module are all inlined, and nothing is fetched at
runtime. This script proves that the committed file really is the output of
`tools/build-3d.py` and that it stays offline, then prints a report for the release gate.

Usage:  python3 tools/build-bundle.py [--json PATH]
Exit 0 = bundle is reproducible and offline. Exit 1 = a problem was found.
"""
import argparse
import hashlib
import importlib.util
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
WWW = ROOT / 'Puzdebi/www'
HTML = WWW / 'index.html'

# Absolute URL strings that are namespaces or upstream comments, never loaded.
ALLOWED_URLS = {
    'http://www.w3.org/2000/svg',
    'http://www.w3.org/1999/xhtml',
    'https://github.com/mrdoob/three.js/pull/23228',
}
REQUIRED_MARKERS = ['id="pb3d-stage"', 'id="pb14-clear"', 'id="pb13-pop"', 'id="three-r147"', 'id="bingo3d"',
                    'id="engine"', 'id="sound-assets"']


def load_builder():
    spec = importlib.util.spec_from_file_location('puzdebi_build_3d', ROOT / 'tools/build-3d.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', type=pathlib.Path, default=None)
    args = ap.parse_args()

    problems = []
    html = HTML.read_text(encoding='utf-8')
    sha = hashlib.sha256(html.encode('utf-8')).hexdigest()

    # 1. the bundle must be exactly what the build recipe produces
    build3d = load_builder()
    rebuilt = build3d.build(build3d.strip(html))
    if rebuilt != html:
        problems.append('index.html is not the output of tools/build-3d.py (run python3 tools/build-3d.py)')

    # 2. every inlined part is present
    for marker in REQUIRED_MARKERS:
        if marker not in html:
            problems.append(f'missing inlined part: {marker}')

    # 3. offline: no resource reference leaves the device
    for pat in ('src="http', "src='http", 'href="http', "href='http", 'url(http', '@import'):
        if pat in html:
            problems.append(f'remote/external reference found: {pat}')
    for m in re.finditer(r'<link\b[^>]*>', html):
        if 'href="data:' not in m.group(0):
            problems.append(f'external <link> found: {m.group(0)[:60]}')

    urls = sorted(set(re.findall(r'https?://[^\s"\'<>)]+', html)))
    unexpected = [u for u in urls if u not in ALLOWED_URLS]
    if unexpected:
        problems.append(f'unexpected absolute URLs: {unexpected[:5]}')

    # 4. single file bundle
    files = sorted(p.name for p in WWW.iterdir() if p.is_file())
    if files != ['index.html']:
        problems.append(f'www should contain only index.html, found {files}')

    # 5. approval hash state (reported, never written here: approval is a human step)
    approval = (ROOT / 'release-approved.sha256')
    approved = approval.read_text().strip() if approval.exists() else ''
    report = {
        'index_sha256': sha,
        'approved_sha256': approved,
        'approval_matches': approved == sha,
        'bytes': len(html.encode('utf-8')),
        'www_files': files,
        'inlined': [m.split('"')[1] for m in REQUIRED_MARKERS if 'id="' in m],
        'absolute_urls': urls,
        'reproducible': rebuilt == html,
        'problems': problems,
        'result': 'PASS' if not problems else 'FAIL',
    }
    text = json.dumps(report, ensure_ascii=False, indent=2)
    print(text)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(text + '\n', encoding='utf-8')
    return 0 if not problems else 1


if __name__ == '__main__':
    sys.exit(main())
