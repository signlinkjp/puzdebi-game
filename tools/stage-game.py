#!/usr/bin/env python3
"""Stage a validated single-file v0.3.0 game. Does not certify gameplay."""
import argparse, hashlib, pathlib, shutil, sys
p=argparse.ArgumentParser();p.add_argument('html',type=pathlib.Path);p.add_argument('--with-approved-layout',action='store_true');a=p.parse_args()
r=pathlib.Path(__file__).resolve().parents[1]; raw=a.html.read_bytes(); h=hashlib.sha256(raw).hexdigest()
if h in (r/'reference/old-source-sha256.txt').read_text().split():sys.exit('HOLD: known v0.2.3 source; use v0.3.0.')
s=raw.decode('utf-8');
if '0.3.0' not in s or "gameMode:'normal'" not in s or "'practice'" not in s:sys.exit('HOLD: expected v0.3.0 and both modes (manual review required).')
if a.with_approved_layout:
    if '/* v0.2.3 layout tuning:' in s:sys.exit('Layout already exists; review instead of duplicate injection.')
    if '</head>' not in s:sys.exit('No </head>; integrate CSS manually.')
    css=(r/'reference/approved-layout.css').read_text();s=s.replace('</head>','<style id="approved-layout-reference">'+css+'</style></head>',1)
# Any new stage revokes release readiness.
(r/'release-approved.sha256').unlink(missing_ok=True)
(r/'Puzdebi/www/index.html').write_text(s,encoding='utf-8');print('Staged for DEBUG; release remains HOLD. Verify all tests and layout first.')
