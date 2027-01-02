/* Offline logic test for the English viewer, with small DOM stubs. Run with Node.js. */
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const path = require('node:path');
const html = fs.readFileSync(path.join(__dirname,'replay.html'),'utf8');
const runs = JSON.parse(fs.readFileSync(path.join(__dirname,'data/runs.json'),'utf8'));
const els = {};
for(const m of html.matchAll(/\bid="([^"]+)"/g)){
  els[m[1]] = {innerHTML:'',textContent:'',value:'',options:[],add(x){this.options.push(x)},setAttribute(k,v){this[k]=v}};
}
const context=vm.createContext({document:{getElementById(id){assert(els[id],id);return els[id]}},
  Option:class{constructor(t,v){this.value=v;this.text=t}}});
const run=code=>vm.runInContext(code,context);
run(html.split('<script>')[1].split('</script>')[0]);
assert(els.insight.innerHTML.includes('histories match'));
assert(!els.lines.innerHTML.includes('Booked BK-1'));
assert.equal(els.pick.options.length,46);
for (let i=0;i<46;i++){
 els.pick.value=String(i);
 els.pick.onchange();
 const pair=JSON.parse(run("JSON.stringify(D[+$('pick').value].slice(3))"));
 for(let j=0;j<2;j++){
    const r=runs[2*i+j],x=pair[j];
    assert.equal(x.id,r.id);
    assert.deepEqual(x.log,r.reads.events.filter(e=>e.job!=='K'&&e.actor!=='observer').map(e=>[e.tick,e.actor,e.kind,e.detail]));
    assert.equal(x.s,r.actual.sends);assert.equal(x.n,r.actual.after);assert.equal(x.send,r.actual.invalid_send);
    assert.equal(x.commit,r.actual.invalid_commit);assert.equal(x.ui,r.actual.status)
 }
 for(let b=0;b<2;b++){
   const tr=els.lines.innerHTML;
   for(const el of [els.lines,els.head,els.insight,els.logs])assert(!/undefined|null|NaN/.test(el.innerHTML));
   if(!b) assert(!els.logs.innerHTML.match(/EFFECT_COMMIT|DUPLICATE|REQUEST_LOST|REVOCATION_COMMIT/));
   if(b&&i===1){assert(els.insight.innerHTML.includes('A 20 · B 80'));assert(tr.includes('Original booking returned'))}
   pair.forEach((r,j)=>{
      const td=tr.split('<tr>').pop().split('<td class="">')[j+1];
      assert(td.includes(b?r.n+' booked':r.ui));assert(td.includes(r.s+' submitted'))
   })
   els.see.onclick()
 }
}
console.log('46 pairs verified against 92 saved cases in both views.');
