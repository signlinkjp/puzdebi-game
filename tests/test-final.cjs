const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');const html=fs.readFileSync(__dirname+'/../Puzdebi/www/index.html','utf8');const E=vm.runInNewContext(html.match(/<script id="engine">([\s\S]*?)<\/script>/)?.[1]+';Engine');
const Survival=vm.runInNewContext(html.match(/<script id="survival-rules">([\s\S]*?)<\/script>/)[1]+';Survival');let n=0;const eq=(a,b)=>{assert.deepStrictEqual(JSON.parse(JSON.stringify(a)),JSON.parse(JSON.stringify(b)));n++};
for(let depth=0;depth<=6;depth++){eq(Survival.chain(depth),[{ms:0,life:0},{ms:0,life:0},{ms:0,life:1},{ms:5000,life:2},{ms:10000,life:3},{ms:15000,life:3},{ms:15000,life:3}][depth]);}
eq(Survival.maxLife,12);eq(Survival.apply(180000,12,10000,3),{time:190000,life:12});eq(Survival.apply(1000,15,0,0),{time:1000,life:12});eq(Survival.apply(1000,11,0,3),{time:1000,life:12});eq(Survival.apply(1000,0,0,-1),{time:1000,life:0});
const rng=()=>Math.random();for(let t=0;t<60;t++){let card=E.makeCard(rng),drawn=[],awarded=[],score=0;for(let k=0;k<75;k++){let d=E.draw(card,drawn,awarded,rng);if(!d)break;assert(!drawn.includes(d.n));n++;drawn=d.drawn;awarded=d.awarded;score+=d.score;if(d.full){eq(score,352000);eq(d.awarded.length,12);break;}}}
for(let j=0;j<200;j++){let b=E.initial(false,rng,7);eq(b.length,49);eq(E.find(b).length,0);eq(E.addCredit(j%6,10),5)}
console.log('PASS',n,'core engine and survival assertions');
