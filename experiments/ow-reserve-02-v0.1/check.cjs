/* Optional check of the offline viewer with Node 18+. Use a trusted local copy. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const path=require('node:path');
const html=fs.readFileSync(path.join(__dirname,'OW-RESERVE-02.html'),'utf8');
const parts=Array.from(html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g),r=>r[1]);
const output=process.argv[2]||'output';
const csv=name=>fs.readFileSync(path.join(output,name+'.csv'),'utf8').trimEnd().split(/\r?\n/).slice(1);
const globals={};
vm.createContext(globals);
vm.runInContext(parts[0],globals);
let d=0,n=0;
for(const line of csv('day')){
 const [p,s,a,t,paid]=line.split(',');
 assert.equal(globals.pay(p,'E',a==='1'?'F':'',s==='1',t),paid);d++;
}
for(const line of csv('week')){
 const [p,a,t,...vals]=line.split(',');
 assert.equal(globals.week(p,a,t).join(','),vals.join(','));n++;
}
assert.equal(n,262144);assert.equal(d,32);
class Part{
 constructor(){this.children=[];this.checked=false;this.attrs={}}
 append(x){this.children.push(x)}
 setAttribute(k,v){this.attrs[k]=v}
}
let ui={};
for(const m of html.matchAll(/ id="(\w+)"/g))ui[m[1]]=new Part();
ui.newWins.checked=true;
globals.document={getElementById:x=>ui[x],createElement:()=>new Part()};
vm.runInContext(parts[1],globals);
for(let s of [false,true])for(let a of [false,true])for(let t of [false,true]){
 ui.arrival.checked=a;ui.scan.checked=s;ui.newWins.checked=t;ui.arrival.onchange();
 assert.equal(ui.dayrows.innerHTML.split('<tr>').length,5);
 assert(!ui.headlines.innerHTML.includes('undefined'));
}
for(const name of ['full','pause','none'])ui[name].onclick();
for(const name of ['arrivals','tickets'])for(const b of ui[name].children)b.onclick();
assert(!ui.tracks.innerHTML.includes('undefined'));
console.log('Viewer calculation verified on 32 day and 262144 extension rows. Input handlers exercised.');
