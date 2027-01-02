/* Controle met Node in een gesimuleerde pagina, zonder grafische browser. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('replay.html','utf8'),nodes={},bt=[];
const mk=()=>({value:'',dataset:{},setAttribute(k,v){this[k]=v},appendChild(o){if(o.id)nodes[o.id]=o}});
for(let m of html.matchAll(/id="(\w+)"/g))nodes[m[1]]=mk();
for(let m of html.matchAll(/data-c="(\d+)"/g)){let o=mk();o.dataset.c=m[1];bt.push(o)}
const context={document:{getElementById:k=>nodes[k],querySelectorAll:s=>bt,createElement:mk},window:{scrollTo(){}}};
vm.createContext(context);
vm.runInContext(html.split('<script>')[1].split('</script>')[0],context);
assert(nodes.later.textContent.includes('round 5'));
bt[1].onclick();assert(nodes.later.textContent.includes('4 and 5'));
nodes.budget.value='10';nodes.budget.onchange();assert(nodes.later.textContent==='');
nodes.v0.onclick();assert.equal(nodes.v0.textContent,'1');nodes.a0.onclick();assert.equal(nodes.a0.textContent,'No');
nodes.level.onclick();assert.equal(nodes.a0.textContent,'No');
nodes.reset.onclick();assert.equal(nodes.a0.textContent,'Yes');
const rows=k=>fs.readFileSync(k+'.csv','utf8').trim().split(/\r?\n/).slice(1).map(l=>l.split(','));
let n=0;
for(let [v,a,...values] of rows('uitvoering')){
 ['nu','waarde','oud','blijven'].forEach((rule,i)=>{
  let actual=context.book(v,a,rule,6).map(o=>+o.paid).join('');
  assert.equal(actual,values[i]);n++;
 });
}
assert.equal(n,236196);
let c=0;
for(let [v,s,options] of rows('voorkeur')){
 let answer=context.best(v,6);assert.equal(answer.mx,Number(s));assert.equal(answer.options.sort().join('|'),options);c++
}
assert.equal(c,243);
console.log('English replay checked. 236.196 besluitenreeksen en 243 voorkeurstabellen kloppen. Gesimuleerde pagina, geen visuele controle.');
