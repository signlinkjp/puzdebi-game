const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict'),path=require('path');
const base=fs.readFileSync(__dirname+'/test-app-vm.cjs','utf8').split('const T=window.TEST')[0].replace("__dirname+'/index.html'","__dirname+'/../Puzdebi/www/index.html'");
const card=Array.from({length:25},(_,i)=>i===12?0:Math.floor(i%5)*15+Math.floor(i/5)+1);
const original={board:Array.from({length:49},(_,i)=>'BINGO'[i%5]),card,drawn:card.filter(Boolean).slice(0,5),best:{new:99,carry:5},stage:'active',gameMode:'normal',remaining:0,life:5,cardAge:1,credit:5,pending:{n:75,remaining:3000,due:null},score:1234};
function boot(state){const program=base.replace('const storage=new Map();',`const storage=new Map([['puzdebi-final-v030-normal',${JSON.stringify(JSON.stringify(state))}]]);`)+'\n({T:window.TEST,storage,els,timers})';return vm.runInNewContext(program,{require,__dirname,console},{timeout:15000})}
let a=boot(original);assert.equal(a.T.s.stage,'over');assert.equal(a.T.s.cardAge,2);assert.equal(a.T.s.credit,0);assert.equal(a.T.s.pending,null);assert.equal(a.T.s.score,1234);
let b=boot({...original,remaining:60000,animationRemaining:900,celebrateRemaining:0});assert.equal(b.T.s.stage,'active');assert.equal(b.T.s.pending?.n,75);assert.equal(JSON.parse(b.storage.get('puzdebi-final-v030-normal')).animationRemaining>0,true);
console.log('PASS reload: deadline finalizes carry once, pending cancelled; chain lock persists');

let c=boot({...original,remaining:60000,life:12});assert.equal(c.T.s.life,10);assert.equal(c.T.s.score,1234);console.log('PASS No.012 saved life clamps to 10, existing score preserved');
