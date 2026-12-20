/* Zero-dependency integration tests with a simulated DOM, not a visual browser test. */
const assert=require("node:assert/strict"),fs=require("fs"),vm=require("vm"),path=require("path");
const root=path.resolve(__dirname,"..");
const data=JSON.parse(fs.readFileSync(path.join(root,"data/register.json"),"utf8"));
const els=new Map(), listeners={}, hashes={hash:""}, documentHandlers={};
class E {
  constructor(){this.value="";this.innerHTML="";this.textContent="";this.handlers={};this.dataset={};this.attrs={};this.classes=new Set();this.classList={toggle:(k,on)=>on?this.classes.add(k):this.classes.delete(k)};}
  addEventListener(k,f){this.handlers[k]=f} append(){} setAttribute(k,v){this.attrs[k]=v} removeAttribute(k){delete this.attrs[k]} focus(){} scrollIntoView(){} click(){this.handlers.click?.({preventDefault(){}})}
}
const get=s=>{if(!els.has(s))els.set(s,new E());return els.get(s)};
let exported;
const nav=["register","matrix","method","sources"].map(v=>{const e=new E();e.dataset.view=v;return e});
const doc={querySelector:get,querySelectorAll:s=>s==="nav [data-view]"?nav:[],createElement:()=>new E(),addEventListener:(k,f)=>documentHandlers[k]=f};
const context={document:doc,window:{OW_REGISTER:data,addEventListener:(k,f)=>listeners[k]=f},location:hashes,history:{replaceState(a,b,h){hashes.hash=h}},URL:{createObjectURL(blob){exported=blob;return"blob:test"},revokeObjectURL(){}},Blob,Intl,Date,Map,JSON,requestAnimationFrame:f=>f(),setTimeout:()=>{},console,decodeURIComponent};
vm.runInNewContext(fs.readFileSync(path.join(root,"assets/app.js"),"utf8"),context);
const choose=(sel,value)=>{let e=get(sel);e.value=value;e.handlers.change()};
const search=value=>{let e=get("#search");e.value=value;e.handlers.input()};
const numRecords=()=>[...get("#dossier-list").innerHTML.matchAll(/class="record"/g)].length;
const hash=h=>{hashes.hash=h;listeners.hashchange()};
const eventClick=(dataset={},attrs=[])=>documentHandlers.click({target:{closest:()=>({dataset,hasAttribute:k=>attrs.includes(k)})}});
(async()=>{
  assert.equal(numRecords(),21);
  assert.equal(data.entries.filter(e=>e.kind==="deterministic").length,2);
  assert.equal(data.entries.filter(e=>e.kind==="specification").length,9);
  assert.equal(data.entries.filter(e=>e.kind==="instrument").length,5);
  assert.equal(data.entries.filter(e=>e.kind==="software").length,4);
  assert.equal(data.entries.filter(e=>e.kind==="walkthrough").length,1);
  assert.equal(data.entries.filter(e=>e.verdict==="PASS").length,1);
  choose("#kind","specification");assert.equal(numRecords(),9);
  choose("#status","EXECUTED");assert.equal(numRecords(),0);assert.equal(get("#export").disabled,true);
  get("#clear").click();assert.equal(numRecords(),21);
  search("kaart 09");assert.match(get("#dossier-list").innerHTML,/data-id="card-09"/);
  hash("#dossier/card-09");assert.match(get("#dossier").innerHTML,/Geen runbewijs voor deze onuitgevoerde toets/);
  assert.match(get("#dossier").innerHTML,/twee REVOKED/);
  assert.ok(get(".register-layout").classes.has("detail-open"));
  eventClick({},["data-back"]);assert.ok(!get(".register-layout").classes.has("detail-open"));
  get("#clear").click();choose("#kind","deterministic");get("#export").click();assert.equal(JSON.parse(await exported.text()).entries.length,2);
  hash("#matrix");assert.equal([...get("#matrix").innerHTML.matchAll(/<tbody>|<tr>/g)].length,23);
  hash("#method");assert.match(get("#method").innerHTML,/Uitvoering ≠ verdict/);
  hash("#sources");assert.match(get("#sources").innerHTML,/20 gelezen bestanden/);
  hash("#dossier/check-replay");assert.match(get("#dossier").innerHTML,/Blind: 4\/5 contractschendingen/);
  hash("#%ZZ");assert.equal(nav[0].attrs["aria-current"],"page");
  get("#clear").click();eventClick({collection:"cards"});assert.equal(numRecords(),9);eventClick({collection:"cards"});assert.equal(numRecords(),21);
  const js=fs.readFileSync(path.join(root,"data/register.js"),"utf8");let env={window:{}};vm.runInNewContext(js,env);assert.equal(JSON.stringify(env.window.OW_REGISTER),JSON.stringify(data));
  console.log("PASS: dataset consistency, kind/status/search, selection, empty state, JSON export, matrix, method, sources, deep links, malformed hash, collection filters, mobile detail state (simulated DOM).");
})().catch(err=>{console.error(err);process.exit(1)});
