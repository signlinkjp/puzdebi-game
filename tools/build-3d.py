#!/usr/bin/env python3
"""Rebuild Puzdebi/www/index.html: the offline single-file game + the 3D bingo stage.

The built index.html is committed. This script is the reproducible recipe, and it is
idempotent: every generated block (styles, scripts, render hook, No.013 patches) is
first removed, then re-applied, so it can be run again at any time.

What it adds on top of the hand-maintained game file
- No.011/No.013 3D bingo stage: three.js r147 UMD (MIT, unmodified) inlined from
  tools/three147.min.js plus tools/bingo3d.js, so the page stays one offline HTML file
  with no external request and works from file:// in WKWebView.
- No.013 pop typography, bigger puzzle letters, readable carry note (CSS only).
- No.013 haptics: s.vibrate preference + haptic() helper that talks to the native
  WKScriptMessageHandler named "haptic" and falls back to navigator.vibrate.

Usage:  python3 tools/build-3d.py        (safe to re-run)
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
HTML = ROOT / 'Puzdebi/www/index.html'
TOOLS = ROOT / 'tools'

# --------------------------------------------------------------------------- CSS
CSS_POP = """<style id="pb13-pop">
/* No.013: pop rounded typography using bundled iOS system fonts only (no web font, no network),
   a readable carry note and bigger, bolder puzzle letters. */
:root{--rounded:ui-rounded,"Hiragino Maru Gothic ProN","Hiragino Maru Gothic Pro","ヒラギノ丸ゴ ProN W4","YuGothic","Yu Gothic","M PLUS Rounded 1c","Rounded Mplus 1c","Arial Rounded MT Bold","Hiragino Sans","Noto Sans JP",system-ui,-apple-system,sans-serif}
body,button,select,input,textarea,dialog{font-family:var(--rounded)}
body{font-weight:800;letter-spacing:.012em}
h1,h2,.sidehead h2,.cardhead,.number,.tile,.notice,.sidehead #drawstatus,.run-card h2,#runTitle,.celebrate-copy,.setting,.rules,.drawtext,#carryInfo,#history{font-family:var(--rounded)}
h1{font-weight:1000;letter-spacing:-.03em}
h2{font-weight:1000;letter-spacing:.07em}
button{font-weight:900;letter-spacing:.02em}
.notice{font-weight:1000;letter-spacing:.03em}
.sidehead #drawstatus{font-weight:1000;letter-spacing:.05em}
.cardhead{font-weight:1000;letter-spacing:.04em}
#carryInfo{font-size:11px;font-weight:900;color:#6a3a00;background:linear-gradient(#fff8d8,#ffe6a2);border:1px solid #dda93c;border-radius:999px;padding:3px 9px;line-height:1.3;display:inline-block;justify-self:start;max-width:100%;box-shadow:0 1px 0 #f0d79d,inset 0 1px #fffdf3;white-space:normal;letter-spacing:.01em}
#carryInfo:empty{display:none}
#history{color:#46567a;font-weight:800}
#winCard span.free{font-size:clamp(7px,1.4dvh,11px);letter-spacing:0;line-height:1.05}
.tile{font-family:ui-rounded,"Arial Rounded MT Bold","Hiragino Maru Gothic ProN",var(--rounded);font-weight:1000;letter-spacing:0;font-size:clamp(20px,6.2vw,44px);-webkit-text-stroke:1px rgba(255,255,255,.72);paint-order:stroke fill;text-shadow:0 2px 0 rgba(0,0,0,.22),0 3px 7px rgba(10,26,50,.32)}
@media(max-width:570px) and (orientation:portrait){.tile{font-size:clamp(22px,7.4vw,40px)}.number{font-size:clamp(12px,4.2vw,18px)}.cardhead{font-size:clamp(14px,4vw,18px)}}
@media(max-height:700px) and (orientation:portrait){.tile{font-size:clamp(20px,7vw,34px)}}
@media(orientation:landscape) and (max-height:530px){.tile{font-size:clamp(16px,6.2dvh,30px)}}
</style>"""

CSS_3D = """<style id="pb3d-stage">
/* No.011/No.013: 3D bingo stage (Three.js, inlined). 2D puzzle, HUD, buttons and home are untouched. */
body.pb3d-on .side{position:relative}
.pb3d-canvas{position:absolute;display:none;pointer-events:none;z-index:3}
body.pb3d-on .pb3d-canvas{display:block}
body.pb3d-on #card{background:none!important;border-color:transparent!important;box-shadow:none!important}
body.pb3d-on #card .number{background:none!important;border-color:transparent!important;box-shadow:none!important;color:transparent!important;outline:none!important;text-shadow:none!important}
body.pb3d-on #card .cardhead{color:transparent!important;text-shadow:none!important}
body.pb3d-on #ball{background:none!important;box-shadow:none!important;border-color:transparent!important;animation:none!important}
body.pb3d-on #ball span{background:none!important;color:transparent!important;box-shadow:none!important}
body.pb3d-on #ball b,body.pb3d-on #ball small{color:transparent!important}
/* No.013: the card now starts at the top row (beside AUTO BINGO), owns a wider column and the
   two text lines move to a full-width row underneath, so the empty band above the card is used
   and the whole board is larger. */
@media(max-width:570px) and (orientation:portrait){
 body.pb3d-on .side{grid-template-columns:minmax(0,.78fr) minmax(0,1.22fr);row-gap:4px}
 body.pb3d-on #card{grid-row:1/5;grid-column:2;align-self:start;padding:3px;gap:2px}
 body.pb3d-on #carryInfo{grid-column:1/-1;grid-row:5}
 body.pb3d-on #history{grid-column:1/-1;grid-row:6}
 body.pb3d-on .side:has(.manualbtn:not([hidden])) #carryInfo{grid-row:6}
 body.pb3d-on .side:has(.manualbtn:not([hidden])) #history{grid-row:7}
 body.pb3d-on .drawbox{align-self:stretch;flex-direction:column;justify-content:center;gap:2px}
 body.pb3d-on .ball{width:46px}
 body.pb3d-on .drawtext{text-align:center}
}
@media(orientation:landscape) and (max-height:530px){
 body.pb3d-on .side{grid-template-columns:minmax(0,.82fr) minmax(0,1.18fr)}
 body.pb3d-on #card{grid-row:1/6;grid-column:2;align-self:start;padding:3px;gap:2px}
 body.pb3d-on #carryInfo{grid-column:1/-1;grid-row:6}
 body.pb3d-on #history{grid-column:1/-1;grid-row:7}
 body.pb3d-on .drawbox{align-self:stretch;flex-direction:column;justify-content:center;gap:2px}
 body.pb3d-on .ball{width:44px}
 body.pb3d-on .drawtext{text-align:center}
}
</style>"""

# --------------------------------------------------------------- renderSide hook
HOOK_OLD = "if(s.stage!=='active')$('drawstatus').textContent=T(s.stage==='over'?'GAME OVER':'スタート待ち')}"
HOOK_NEW = ("if(s.stage!=='active')$('drawstatus').textContent=T(s.stage==='over'?'GAME OVER':'スタート待ち');"
            "try{if(window.PB3D)window.PB3D.sync(s);else window.__pb3dLast=s}catch(e){}}")

# ------------------------------------------------------------ No.013 game patches
# (old, new) pairs inside the hand-maintained game script/markup. Each `old` must be
# unique in the file; each `new` must contain `old` so the patch can be undone.
PATCHES = [
    # --- settings: vibration toggle (markup + translation) ---
    ("<label class=\"setting\"><div>ビンゴ抽選モード<p>",
     "<label class=\"setting\"><div>バイブ<p>タップ・消去・ビンゴで振動します（iPhone）</p></div>"
     "<input type=\"checkbox\" id=\"vibrate\"></label><label class=\"setting\"><div>ビンゴ抽選モード<p>"),
    ("['効果音','Sound effects'],",
     "['効果音','Sound effects'],['バイブ','Vibration'],"
     "['タップ・消去・ビンゴで振動します（iPhone）','Vibrates on tap, clear and bingo (iPhone only)'],"),
    # --- state + preference persistence ---
    ("sound:true,bgm:true,reduced:false,shuffleNext:false",
     "sound:true,bgm:true,reduced:false,vibrate:true,shuffleNext:false"),
    ("for(const k of ['sound','bgm','reduced'])if(typeof globalPrefs[k]==='boolean')s[k]=globalPrefs[k];",
     "for(const k of ['sound','bgm','reduced','vibrate'])if(typeof globalPrefs[k]==='boolean')s[k]=globalPrefs[k];"),
    ("globalPrefs={language:uiLang,sound:s.sound,bgm:s.bgm,reduced:s.reduced,bingoMode:s.bingoMode};",
     "globalPrefs={language:uiLang,sound:s.sound,bgm:s.bgm,reduced:s.reduced,vibrate:s.vibrate,bingoMode:s.bingoMode};"),
    ("$('sound').checked=s.sound;$('bgm').checked=s.bgm;$('reduced').checked=s.reduced;",
     "$('sound').checked=s.sound;$('bgm').checked=s.bgm;$('reduced').checked=s.reduced;$('vibrate').checked=s.vibrate;"),
    ("s.reduced=$('reduced').checked;let nextMode=$('bingoMode').value;",
     "s.reduced=$('reduced').checked;s.vibrate=$('vibrate').checked;let nextMode=$('bingoMode').value;"),
    # --- haptic helper: native WKScriptMessageHandler first, navigator.vibrate fallback ---
    ("function sound(name,volume=.65,duck=0){",
     "function haptic(kind){if(!s.vibrate)return;const k=kind||'light';try{"
     "const br=window.webkit&&window.webkit.messageHandlers&&window.webkit.messageHandlers.haptic;"
     "if(br&&typeof br.postMessage==='function'){br.postMessage(k);return}"
     "if(typeof navigator.vibrate!=='function')return;"
     "const pat=k==='success'?[14,45,26]:k==='error'?[36,55,36]:k==='heavy'?[40]:k==='medium'?[22]:[10];"
     "navigator.vibrate(pat)}catch(e){}}\n"
     "function sound(name,volume=.65,duck=0){"),
    # --- haptic call sites: tap / swap / chain / bingo / miss / game over ---
    ("notice('交換するブロックを選択',0);renderBoard();",
     "notice('交換するブロックを選択',0);haptic('light');renderBoard();"),
    ("[shown[a],shown[b]]=[shown[b],shown[a]];drag.changed=true;sound('swap',.33);",
     "[shown[a],shown[b]]=[shown[b],shown[a]];drag.changed=true;sound('swap',.33);haptic('light');"),
    ("function soundFrame(f){if(f.kind==='match')sound('chain'+Math.min(8,Math.max(1,f.depth)),.58, .28);else sound(f.kind,.72,.45)}",
     "function soundFrame(f){if(f.kind==='match'){haptic(f.depth>=4?'heavy':f.depth>=2?'medium':'light')"
     "}else if(f.kind==='bomb'||f.kind==='cross'){haptic('medium')}"
     "if(f.kind==='match')sound('chain'+Math.min(8,Math.max(1,f.depth)),.58, .28);else sound(f.kind,.72,.45)}"),
    ("if(result.depth===0&&!itemUse)sound('fail',.42);",
     "if(result.depth===0&&!itemUse){sound('fail',.42);haptic('error')}"),
    ("sound('bingoVoice',.95,2.8);",
     "sound('bingoVoice',.95,2.8);haptic('success');"),
    ("sound('over',.65);",
     "sound('over',.65);haptic('error');"),
    # --- No.013: the FREE cell of the celebration card keeps its own smaller type ---
    ("let e=document.createElement('span');e.textContent=n===0?'FREE':String(n);",
     "let e=document.createElement('span');e.textContent=n===0?'FREE':String(n);if(n===0)e.classList.add('free');"),
]

BLOCK_PATTERNS = [
    r'<style id="pb13-pop">.*?</style>',
    r'<style id="pb3d-stage">.*?</style>',
    r'<script id="three-r147">\n?.*?\n?</script>\n?',
    r'<script id="bingo3d">\n?.*?\n?</script>\n?',
]


def strip(html: str) -> str:
    """Remove every generated block so the file returns to the hand-maintained state."""
    for pat in BLOCK_PATTERNS:
        html = re.sub(pat, '', html, flags=re.S)
    if HOOK_NEW in html:
        html = html.replace(HOOK_NEW, HOOK_OLD, 1)
    for old, new in PATCHES:
        if new in html:
            html = html.replace(new, old, 1)
    return html


def build(core: str) -> str:
    html = core
    for old, new in PATCHES:
        if html.count(old) != 1:
            sys.exit(f'HOLD: patch anchor missing or ambiguous ({html.count(old)}): {old[:70]}')
        html = html.replace(old, new, 1)
    assert html.count('</head>') == 1, 'no </head>'
    html = html.replace('</head>', CSS_POP + '</head>', 1)
    html = html.replace('</head>', CSS_3D + '</head>', 1)
    assert html.count(HOOK_OLD) == 1, 'renderSide hook anchor missing'
    html = html.replace(HOOK_OLD, HOOK_NEW, 1)

    three = (TOOLS / 'three147.min.js').read_text(encoding='utf-8')
    mod = (TOOLS / 'bingo3d.js').read_text(encoding='utf-8')
    assert '</script' not in three and '</script' not in mod, 'inlined script would close early'
    block = ('<script id="three-r147">\n' + three + '\n</script>\n'
             '<script id="bingo3d">\n' + mod + '\n</script>\n')
    assert html.rstrip().endswith('</body></html>'), html[-80:]
    html = html.replace('</body></html>', block + '</body></html>', 1)
    return html


def main():
    html = HTML.read_text(encoding='utf-8')
    core = strip(html)
    built = build(core)
    HTML.write_text(built, encoding='utf-8')
    print('built', HTML, len(built), 'chars (core', len(core), ')')


if __name__ == '__main__':
    main()
