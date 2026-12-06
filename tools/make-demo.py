#!/usr/bin/env python3
"""Make a local demo copy of the built page with the game internals exposed (window.TEST),
so the 3D stage can be driven to draw / chip / bingo states for screenshots.
The product file is never modified."""
import pathlib, re, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
src = (ROOT / 'Puzdebi/www/index.html').read_text(encoding='utf-8')
out_dir = ROOT / '.work/demo'  # local only: never shipped
out_dir.mkdir(parents=True, exist_ok=True)

export = ("window.TEST={get s(){return s},set s(v){s=v;shown=v.board.slice();buildBoard();render()},"
          "startRun,finishDraw,pump,render,renderSide,endRun,resetCard,cardHoles,celebrate,"
          "syncClock,selectGameMode,goHome,save,get homeView(){return homeView}};})();")

anchor = "})();</script><script id=\"three-r147\">"
assert anchor in src, 'main script tail anchor missing'
demo = src.replace(anchor, export + "</script><script id=\"three-r147\">", 1)

driver = """
<script id="demo-driver">
window.DEMO={
  ready(){ return !!(window.TEST && window.PB3D && PB3D.ready()); },
  start(){ TEST.startRun(); },
  draw(n){ const t=TEST; t.s.credit=5; t.s.pending={n:n,remaining:1,due:null}; t.finishDraw(); },
  mark(ns){ const t=TEST; for(const n of ns){ if(!t.s.drawn.includes(n)) t.s.drawn.push(n); } t.renderSide(); },
  line(lineIdx){ const t=TEST, L=[[0,1,2,3,4],[5,6,7,8,9],[10,11,12,13,14],[15,16,17,18,19],[20,21,22,23,24],
    [0,5,10,15,20],[1,6,11,16,21],[2,7,12,17,22],[3,8,13,18,23],[4,9,14,19,24],[0,6,12,18,24],[4,8,12,16,20]];
    const nums=L[lineIdx].map(i=>t.s.card[i]).filter(n=>n!==0); t.mark(nums); return nums; },
  award(idx){ const t=TEST; t.s.awarded=idx.slice(); t.renderSide(); },
  state(){ return {stage:TEST.s.stage,card:TEST.s.card.slice(0,5),drawn:TEST.s.drawn.length,awarded:TEST.s.awarded.length,last:TEST.s.last}; }
};
</script>
"""
demo = demo.replace('</body></html>', driver + '</body></html>', 1)
(out_dir / 'index.html').write_text(demo, encoding='utf-8')
print('demo ->', out_dir / 'index.html')
