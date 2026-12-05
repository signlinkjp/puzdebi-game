const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');const html=fs.readFileSync(__dirname+'/../Puzdebi/www/index.html','utf8');const scripts=[...html.matchAll(/<script(?: [^>]*)?>([\s\S]*?)<\/script>/g)].map(x=>x[1]);
class E{constructor(id=''){this.id=id;this.children=[];this.dataset={};this.style={setProperty(){},width:''};this.classList={add(){},remove(){},toggle(){}};this.hidden=id==='opening'||id==='celebration'||id==='runOverlay';this.open=false;this.textContent='';this.attributes={};this.listeners={};this.value='auto';this.checked=false;this.offsetWidth=1;}append(x){this.children.push(x)}replaceChildren(...x){this.children=x}setAttribute(k,v){this.attributes[k]=v}removeAttribute(k){delete this.attributes[k]}addEventListener(k,fn){(this.listeners[k]??=[]).push(fn)}close(){this.open=false;for(const f of this.listeners.close||[])f()}showModal(){this.open=true}contains(){return true}setPointerCapture(){}closest(){return this}getBoundingClientRect(){return {width:49,height:49,x:0,y:0}}querySelector(){return new E()}querySelectorAll(){return []}after(x){this.afterElement=x}remove(){delete els[this.id]}focus(){}}
const ids=[...html.matchAll(/id=['"]([^'"]+)['"]/g)].map(m=>m[1]);const els=Object.fromEntries(ids.map(id=>[id,new E(id)]));const storage=new Map();let time=100000,tick=0;const timers=new Map();function set(fn,ms=0,interval=0){timers.set(++tick,{fn,due:time+ms,interval});return tick}const body=new E('body');const doc={body,hidden:false,getElementById:id=>els[id],createElement:()=>{const e=new E();let id='';Object.defineProperty(e,'id',{get:()=>id,set:v=>{id=v;els[v]=e},configurable:true});return e},documentElement:{lang:'ja'},querySelector:()=>new E(),createTreeWalker:()=>({nextNode:()=>null}),createElementNS:()=>new E(),createDocumentFragment:()=>new E(),addEventListener(){},elementFromPoint:()=>null};const window={addEventListener(){},AudioContext:class{constructor(){this.state='suspended'}}};const Math2=Object.create(Math);Math2.random=()=>.3;class Date2 extends Date{static now(){return time}};const ctx={console,window,document:doc,NodeFilter:{SHOW_TEXT:4},localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)},performance:{now:()=>time},Date:Date2,Math:Math2,matchMedia:()=>({matches:false}),setTimeout:(f,m)=>set(f,m),clearTimeout:id=>timers.delete(id),setInterval:(f,m)=>set(f,m,m),clearInterval:id=>timers.delete(id),requestAnimationFrame:f=>set(f,16),cancelAnimationFrame:id=>timers.delete(id),confirm:()=>true,Audio:class{play(){return Promise.resolve()}pause(){}},Image:class{}};
const context=vm.createContext(ctx);try{vm.runInContext(scripts[0]+scripts[1]+scripts[2]+scripts[3].replace(/\}\)\(\);\s*$/,'window.TEST={get s(){return s},set s(v){s=v;shown=v.board.slice();buildBoard();render();renderRun()},endRun,startRun,finishDraw,pump,save,render,selectGameMode,resetCard,cardHoles,recovery,syncClock,hasLegalMove,rescueBoard,goHome,get homeView(){return homeView},get uiLang(){return uiLang}};})();'),context,{timeout:15000})}catch(e){console.error(e.stack);process.exit(1)}
const T=window.TEST;assert(T);console.log('app initialization PASS',T.s.stage,T.s.gameMode,T.s.board.length);
function holes(n){T.s.drawn=T.s.card.filter(x=>x!==0).slice(0,n)}
function runAt(age,n,why='time'){T.startRun();T.s.cardAge=age;holes(n);T.s.credit=5;T.s.pending={n:75,remaining:2000,due:null};T.endRun(why);assert.equal(T.s.credit,0);assert.equal(T.s.pending,null)}
runAt(1,4);assert.equal(T.s.cardAge,1);assert.equal(T.cardHoles(),0);
runAt(1,5);assert.equal(T.s.cardAge,2);assert.equal(T.cardHoles(),5);
runAt(2,9);assert.equal(T.s.cardAge,1);assert.equal(T.cardHoles(),0);
runAt(1,8);assert.equal(T.s.cardAge,2);runAt(2,10);assert.equal(T.s.cardAge,3);assert.equal(T.cardHoles(),10);
runAt(3,23);assert.equal(T.s.cardAge,1);
runAt(1,5,'quit');assert.equal(T.s.cardAge,1);assert.equal(T.cardHoles(),0);
T.selectGameMode('practice');assert.equal(T.s.gameMode,'practice');T.startRun();assert.equal(T.s.board.length,49);T.s.remaining=0;T.s.life=0;assert.equal(T.syncClock(),true);T.s.score=12345;T.save();T.selectGameMode('normal');assert.equal(T.s.gameMode,'normal');assert.notEqual(T.s.score,12345);T.selectGameMode('practice');assert.equal(T.s.score,12345);assert.equal(T.s.best.new,0);
console.log('PASS card transitions, credit discard, practice independence and survival');
// Additional deterministic state transitions; no browser or device claim.
T.selectGameMode('normal');
runAt(1,12,'life');assert.equal(T.s.cardAge,2);assert.equal(T.cardHoles(),12);
runAt(2,12,'time');assert.equal(T.s.cardAge,3);assert.equal(T.cardHoles(),12);
T.startRun();assert.equal(T.s.recordClass,'carry');T.s.score=94000;T.save();assert.equal(T.s.best.carry,0);T.endRun('quit');assert.equal(T.s.best.carry,94000);
T.startRun();assert.equal(T.s.recordClass,'new');T.s.score=72000;T.endRun('life');assert.equal(T.s.best.new,72000);assert.equal(T.s.best.carry,94000);
T.startRun();assert.equal(T.s.life,12);assert.equal(els.life.textContent,'12/12');T.s.remaining=179000;T.recovery(15000,0);assert.equal(T.s.remaining,194000);T.save();assert.equal(JSON.parse(storage.get('puzdebi-final-v030-normal')).remaining,194000);
els.opening.hidden=true;T.s.credit=5;T.s.bingoMode='manual';T.pump();assert.equal(T.s.pending,null);T.s.manualRun=true;T.pump();assert.equal(T.s.pending!==null,true);assert.equal(T.s.credit,4);T.s.manualRun=false;T.endRun('quit');assert.equal(T.s.pending,null);
console.log('PASS cumulative threshold, life/time, score class, uncapped recovery, manual draw');

T.selectGameMode('normal');T.startRun();T.s.cardAge=1;holes(5);T.endRun('life');
const kept=JSON.stringify(T.s.card),marks=JSON.stringify(T.s.drawn),score=T.s.score;
assert.equal(els.resultHome.hidden,false);els.resultHome.onclick();
assert.equal(T.homeView,true);assert.equal(els.runTitle.textContent,'PUZZLE de BINGO!!');assert.equal(els.resultHome.hidden,true);
assert.equal(JSON.stringify(T.s.card),kept);assert.equal(JSON.stringify(T.s.drawn),marks);assert.equal(T.s.score,score);assert.equal(T.s.cardAge,2);
els.readySettings.onclick();assert.equal(els.settingsDialog.open,true);assert.equal(els.restartInSettings.hidden,true);
els.uiLanguage.value='en';els.uiLanguage.onchange();assert.equal(doc.documentElement.lang,'en');assert.equal(T.uiLang,'en');assert.equal(JSON.parse(storage.get('puzdebi-ui-preferences-v1')).language,'en');
els.openPrivacy.onclick();assert.equal(els.privacyDialog.open,true);assert.equal(els.settingsDialog.open,false);assert.equal(els.privacyText.children.length,4);
els.closePrivacy.onclick();assert.equal(els.settingsDialog.open,true);assert.equal(els.privacyDialog.open,false);
els.openAbout.onclick();assert.equal(els.aboutDialog.open,true);els.closeAbout.onclick();assert.equal(els.settingsDialog.open,true);
els.openHelpInSettings.onclick();assert.equal(els.helpDialog.open,true);els.closeHelp.onclick();assert.equal(els.settingsDialog.open,true);
els.bgm.checked=false;els.sound.checked=false;els.reduced.checked=true;els.closeSettings.onclick();assert.equal(T.s.bgm,false);assert.equal(T.s.reduced,true);
T.selectGameMode('practice');assert.equal(T.s.bgm,false);assert.equal(T.s.reduced,true);assert.equal(T.uiLang,'en');
T.selectGameMode('normal');T.startRun();els.settings.onclick();assert.equal(els.restartInSettings.hidden,false);const beforeQuit=JSON.stringify(T.s.card);
els.restartInSettings.onclick();assert.equal(els.quitConfirm!==undefined,true);els.cancelQuit.onclick();assert.equal(T.s.stage,'active');assert.equal(els.settingsDialog.open,true);assert.equal(JSON.stringify(T.s.card),beforeQuit);
els.restartInSettings.onclick();els.confirmQuit.onclick();assert.equal(T.s.stage,'over');assert.equal(T.homeView,true);assert.equal(T.cardHoles(),0);assert.equal(els.settingsDialog.open,false);
els.readySettings.onclick();els.uiLanguage.value='ja';els.uiLanguage.onchange();assert.equal(doc.documentElement.lang,'ja');els.closeSettings.onclick();
console.log('PASS No.009 home carry preservation, language persistence, shared preferences, settings/info navigation, quit/cancel');

T.selectGameMode('normal');T.startRun();assert.equal(T.s.life,12);T.s.life=11;T.recovery(0,3);assert.equal(T.s.life,12);T.s.last=T.s.card[0];T.s.drawn=[T.s.last];T.s.pending={n:75,remaining:3000,due:null};T.render();assert.equal(els.ballnum.textContent,T.s.last);assert(els.lastDrawLabel.textContent.includes('✓'));assert(els.history.textContent.includes('-'));console.log('PASS No.010 life cap and draw result during next draw');
