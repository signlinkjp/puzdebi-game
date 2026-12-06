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

# ------------------------------------------------------- No.014 clear-line stage
CSS_CLEAR = """<style id="pb14-clear">
/* No.014: the line that matched must be unmistakable. A thick glowing beam runs along
   every cleared BINGO line and ends in an arrow head, so the player sees which line
   (and in which direction) was cleared. Works for horizontal, vertical and diagonal
   lines, several lines at once, chains and item rows/columns. In the reduced-motion
   calm mode the beam and arrow are drawn still (no sweep, no sparks, no flashing),
   so the information is never lost. */
#lineLayer{position:absolute;inset:0;pointer-events:none;z-index:6;overflow:visible}
.pb-line{position:absolute;height:0;transform-origin:0 50%;will-change:transform}
.pb-rail{position:absolute;left:0;top:0;width:100%;height:var(--lw,14px);transform:translateY(-50%) scaleX(0);transform-origin:0 50%;border-radius:999px;background:linear-gradient(90deg,#fff3a0 0%,#ffe04d 30%,#fff 62%,#fff 100%);box-shadow:0 0 3px #fff,0 0 8px #ffd93d,0 0 15px #ff9f1a,0 2px 4px rgba(120,60,0,.28);animation:pb-grow .24s cubic-bezier(.2,.75,.25,1) var(--d,0ms) forwards}
.pb-rail::after{content:'';position:absolute;left:0;right:0;top:50%;height:var(--lcore,5px);transform:translateY(-50%);border-radius:999px;background:linear-gradient(90deg,#fff,#fff 55%,#fffef2);box-shadow:0 0 8px #fff;opacity:.96}
.pb-start{position:absolute;left:0;top:0;width:calc(var(--lw,14px) * 1.9);height:calc(var(--lw,14px) * 1.9);border-radius:50%;transform:translate(-50%,-50%) scale(0);background:radial-gradient(circle,#fff 0 28%,#ffe46b 46%,rgba(255,190,40,0) 72%);animation:pb-pop .32s ease-out var(--d,0ms) forwards}
.pb-arrow{position:absolute;left:100%;top:0;width:var(--arw,26px);height:var(--arw,26px);transform:translate(-42%,-50%) scale(0);filter:drop-shadow(0 0 4px #fff) drop-shadow(0 0 11px #ffcf3a);animation:pb-arrow .22s cubic-bezier(.2,.8,.3,1.25) calc(var(--d,0ms) + .18s) forwards}
.pb-arrow svg{display:block;width:100%;height:100%}
.pb-spark{position:absolute;top:0;width:var(--sp,10px);height:var(--sp,10px);margin:calc(var(--sp,10px) / -2) 0 0 calc(var(--sp,10px) / -2);border-radius:50%;background:radial-gradient(circle,#fff 0 34%,#ffe680 56%,rgba(255,200,60,0) 76%);transform:scale(.4);opacity:0;animation:pb-spark .5s ease-out calc(var(--d,0ms) + .14s) forwards}
@keyframes pb-grow{from{transform:translateY(-50%) scaleX(0)}to{transform:translateY(-50%) scaleX(1)}}
@keyframes pb-pop{0%{transform:translate(-50%,-50%) scale(0);opacity:1}100%{transform:translate(-50%,-50%) scale(1.6);opacity:.5}}
@keyframes pb-arrow{0%{transform:translate(-42%,-50%) scale(0) rotate(-16deg);opacity:0}62%{transform:translate(-42%,-50%) scale(1.16) rotate(3deg);opacity:1}100%{transform:translate(-42%,-50%) scale(1) rotate(0);opacity:1}}
@keyframes pb-spark{0%{transform:scale(.4);opacity:0}28%{opacity:1}100%{transform:scale(1.7);opacity:0}}
/* calm mode (settings「演出を減らす」 or iOS Reduce Motion): still, readable, no flashing */
.pb-line.calm .pb-rail{animation:none;transform:translateY(-50%) scaleX(1);box-shadow:0 0 4px #fff,0 0 12px #ffd93d,0 0 20px #ffb020}
.pb-line.calm .pb-arrow{animation:none;transform:translate(-42%,-50%) scale(1);opacity:1}
.pb-line.calm .pb-start{animation:none;transform:translate(-50%,-50%) scale(1.15);opacity:.75}
.pb-line.calm .pb-spark{display:none}
/* the cleared tiles stay readable while the beam runs: the pop is stretched to the
   beam's length instead of shrinking away in a quarter of a second */
.tile.fx{animation:pb-burst .52s cubic-bezier(.2,.7,.3,1) both}
@keyframes pb-burst{0%{opacity:1;filter:brightness(1)}28%{opacity:1;filter:brightness(1.75);transform:scale(1.05)}60%{opacity:.95;filter:brightness(1.08);transform:scale(.94)}100%{opacity:0;transform:scale(.45)}}
.tile.pb-clear{outline:3px solid #fff;outline-offset:-3px;box-shadow:0 0 16px 6px #ffe066,0 0 30px 10px rgba(255,190,60,.35);filter:brightness(1.22);z-index:2}
@media (prefers-reduced-motion: reduce){.pb-line .pb-spark{display:none}}
</style>"""

# ----------------------------------------------------------- No.014 clear-line JS
# Inserted inside the game closure, just before effect(). Draws one beam per cleared
# line (horizontal / vertical / diagonal), several at once for combos, plus the line
# of a rocket / cross item. The beam grows from the first cell and ends in an arrow
# head pointing the way the line was read. In calm mode the beam is drawn still.
CLEAR_FX_JS = r"""let lineTimer=null;
function clearLineFX(frame){
 const layer=$('lineLayer');if(!layer)return;
 clearTimeout(lineTimer);layer.replaceChildren();cells.forEach(e=>e.classList.remove('pb-clear'));
 if(!frame)return;
 const calm=!motion(),n=s.size,cs=(frame.clear||[]).slice(),paths=[];
 if(frame.kind==='match'&&Array.isArray(frame.paths))paths.push(...frame.paths.slice(0,6));
 else if(frame.kind==='rocket'){const r=Math.floor(frame.i/n),c=frame.i%n;
  if(frame.vertical){paths.push(Array.from({length:n},(_,k)=>k*n+c),Array.from({length:n},(_,k)=>(n-1-k)*n+c))}
  else{paths.push(Array.from({length:n},(_,k)=>r*n+k),Array.from({length:n},(_,k)=>r*n+(n-1-k)))}}
 else if(frame.kind==='cross'){const r=Math.floor(frame.i/n),c=frame.i%n;
  paths.push(Array.from({length:n},(_,k)=>r*n+k),Array.from({length:n},(_,k)=>r*n+(n-1-k)),Array.from({length:n},(_,k)=>k*n+c),Array.from({length:n},(_,k)=>(n-1-k)*n+c))}
 paths.forEach((p,idx)=>{
  const a=cells[p[0]],b=cells[p[p.length-1]];if(!a||!b)return;
  const ax=a.offsetLeft+a.offsetWidth/2,ay=a.offsetTop+a.offsetHeight/2,bx=b.offsetLeft+b.offsetWidth/2,by=b.offsetTop+b.offsetHeight/2;
  const dx=bx-ax,dy=by-ay,d0=Math.hypot(dx,dy);if(d0<2)return;
  const ux=dx/d0,uy=dy/d0,pad=a.offsetWidth*.14,tip=Math.max(9,a.offsetWidth*.34);
  const x1=ax-ux*pad,y1=ay-uy*pad,x2=bx+ux*(pad+tip),y2=by+uy*(pad+tip);
  const len=Math.hypot(x2-x1,y2-y1),ang=Math.atan2(y2-y1,x2-x1)*180/Math.PI;
  const lw=Math.max(9,Math.min(18,a.offsetHeight*.19)),delay=idx*30;
  const line=document.createElement('div');line.className='pb-line'+(calm?' calm':'');
  line.style.cssText='left:'+x1.toFixed(1)+'px;top:'+y1.toFixed(1)+'px;width:'+len.toFixed(1)+'px;transform:rotate('+ang.toFixed(2)+'deg);--lw:'+lw.toFixed(1)+'px;--lcore:'+(lw*.36).toFixed(1)+'px;--arw:'+(lw*1.9).toFixed(1)+'px;--d:'+delay+'ms';
  line.innerHTML='<i class="pb-start"></i><i class="pb-rail"></i><b class="pb-arrow"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 12h16M12 4.6l7.4 7.4-7.4 7.4" fill="none" stroke="#fff" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round"/></svg></b>';
  p.forEach((ci,k)=>{const c=cells[ci];if(!c)return;const cx=c.offsetLeft+c.offsetWidth/2,cy=c.offsetTop+c.offsetHeight/2,d=(cx-x1)*ux+(cy-y1)*uy;
   const sp=document.createElement('i');sp.className='pb-spark';sp.style.cssText='left:'+d.toFixed(1)+'px;--sp:'+(a.offsetWidth*.27).toFixed(1)+'px;--d:'+(delay+k*18)+'ms';line.append(sp)});
  layer.append(line);
 });
 if(calm)cs.forEach(i=>{if(cells[i])cells[i].classList.add('pb-clear')});
 lineTimer=setTimeout(()=>{layer.replaceChildren();cells.forEach(e=>e.classList.remove('pb-clear'))},1500);
}
"""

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
    # --- No.014: an own layer above the puzzle for the clear-line beam and its arrow ---
    ("let layer=document.createElement('div');layer.className='fxlayer';layer.id='fxlayer';el.append(layer)",
     "let layer=document.createElement('div');layer.className='fxlayer';layer.id='fxlayer';el.append(layer);"
     "let ll=document.createElement('div');ll.id='lineLayer';el.append(ll)"),
    ("function effect(frame){const el=$('fxlayer');",
     CLEAR_FX_JS + "function effect(frame){const el=$('fxlayer');"),
    ("renderBoard();effect(frame);soundFrame(frame);",
     "renderBoard();clearLineFX(frame);effect(frame);soundFrame(frame);"),
    # --- No.014: give the beam time to be seen before the refill covers the line ---
    ("Math.min(460,285+Math.max(0,f.depth-1)*28)+(f.depth>=5?220:175)",
     "Math.min(640,445+Math.max(0,f.depth-1)*30)+(f.depth>=5?235:190)"),
    ("await sleep(frame.kind==='match'?Math.min(460,285+Math.max(0,frame.depth-1)*28):",
     "await sleep(frame.kind==='match'?Math.min(640,445+Math.max(0,frame.depth-1)*30):"),
    ("await sleep(frame.kind==='match'?(frame.depth>=5?220:175):",
     "await sleep(frame.kind==='match'?(frame.depth>=5?235:190):"),
    ("$('fxlayer').replaceChildren();shown=frame.after;renderBoard();",
     "$('fxlayer').replaceChildren();$('lineLayer')&&$('lineLayer').replaceChildren();cells.forEach(e=>e.classList.remove('pb-clear'));shown=frame.after;renderBoard();"),
    ("$('fxlayer').replaceChildren();shown=s.board.slice();",
     "$('fxlayer').replaceChildren();$('lineLayer')&&$('lineLayer').replaceChildren();cells.forEach(e=>e.classList.remove('pb-clear'));shown=s.board.slice();"),
    ("$('fxlayer').replaceChildren();cells.forEach(e=>e.classList.remove('land','bursting'));",
     "$('fxlayer').replaceChildren();$('lineLayer')&&$('lineLayer').replaceChildren();cells.forEach(e=>e.classList.remove('land','bursting','pb-clear'));"),
]

BLOCK_PATTERNS = [
    r'<style id="pb14-clear">.*?</style>',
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
    html = html.replace('</head>', CSS_CLEAR + '</head>', 1)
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
