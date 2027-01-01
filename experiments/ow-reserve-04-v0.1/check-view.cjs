/* Optional test of the offline viewer using Node.js. Minimal DOM, no rendering. */
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const html = fs.readFileSync(__dirname + '/replay.html', 'utf8');
const ids = Object.fromEntries([...html.matchAll(/ id="(\w+)"/g)].map(m=>[m[1],{}]));
const buttons = [...html.matchAll(/<button data-(case|probe)="(\w+)"/g)].map(m=>({
  dataset:{[m[1]]:m[2]},setAttribute(k,v){this[k]=v},addEventListener(k,f){this[k]=f}
}));
const cells = Array.from({length:4},()=>({}));
const document = {
  body:{dataset:{}}, getElementById:k=>ids[k],
  querySelectorAll:s=>s==='button'?buttons:s==='tbody td:not(.fixed)'?cells:[]
};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{document});
const [header,...lines] = fs.readFileSync(__dirname+'/cases.csv','utf8').trim().split(/\r?\n/);
assert.equal(lines.length,21);
assert.equal(buttons.length,10);
for(const line of lines){
  const [scenario,probe,plan,a,b,free,served,fits,accept,booked,after]=line.split(',');
  buttons.find(b=>b.dataset.case===scenario).click();
  buttons.find(b=>b.dataset.probe===probe).click();
  assert.equal(buttons.filter(b=>b['aria-pressed']==='true').length,2);
  assert.equal(String(document.body.dataset.accept),accept);
  assert.equal(String(document.body.dataset.protected),served);
  assert.equal(String(document.body.dataset.free),free);
  assert.equal(cells.map(c=>c.className[0]).join(''),plan);
  assert.equal(cells.map(c=>c.className.endsWith('used')?'J':c.className[0]).join(''),after);
  assert.equal(ids.decision.textContent.startsWith('Yes'),accept==='1');
  assert(ids.reason.textContent && !ids.reason.textContent.includes('undefined'));
}
console.log("PASS — all 21 viewer choices match the CSV, including the marked slots.");
