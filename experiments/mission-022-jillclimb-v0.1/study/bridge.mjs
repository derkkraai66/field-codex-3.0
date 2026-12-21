// Only the official WASM library receives guest source via Session.run.
// Node hosts the WASM and transports data. It does not evaluate guest JavaScript.
import { readFileSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { createInterface } from 'node:readline';
import { strict as assert } from 'node:assert';
const hash = b => createHash('sha256').update(b).digest('hex');
const read = f => readFileSync(new URL(f, import.meta.url));
const pin = JSON.parse(read('engine/provenance.json'));
const bytes = read('engine/engine_bg.wasm');
assert.equal(hash(bytes),pin.engine_wasm_sha256);
assert.equal(hash(read('engine/engine.js')),pin.engine_js_sha256);
const {default:init, Session} = await import('./engine/engine.js');
const mod = await WebAssembly.compile(bytes);
await init({module_or_path: mod});
const program = read('guest.js').toString('utf8');
const inventory = {node:process.version, wasm:hash(bytes), guest:hash(program),
  imports:WebAssembly.Module.imports(mod), exports:WebAssembly.Module.exports(mod)
  .filter(e=>e.name.startsWith('session_')).map(e=>e.name)};
const file=process.argv[2];
let s;
function run(src) {
  const raw = s.run(src);
  const x = JSON.parse(raw);
  if (x.diagnostic || x.unhandled) throw new Error(raw);
  return {raw,reply:x.log ? JSON.parse(x.log):null};
}
function dispatch({op,arg}) {
  if(op==='hello') return inventory;
  if(op==='dispose'){s?.free();s=undefined;return {disposed:true};}
  let meta={};
  if(op==='new'){
    s?.free(); s=new Session(); meta=run(program);
  } else if(op==='save'){
    const buf=s.save();
    writeFileSync(file,buf,{flag:'wx'});
    meta={sha256:hash(buf),size:buf.length};
  } else if(op==='restore'){
    s?.free();s=undefined;
    const buf=readFileSync(file);
    assert.equal(hash(buf),arg);
    s=Session.restore(new Uint8Array(buf));
    meta={sha256:hash(buf),size:buf.length};
  } else {
    assert.ok(['offer','arm','releaseResume','releaseEffect'].includes(op));
    const src=op+'('+JSON.stringify(arg)+');';
    meta={...run(src),srcHash:hash(src)};
    assert.ok(meta.reply);
  }
  return {...meta, fuel:s.fuel(), memory:s.memory()};
}
for await (const line of createInterface({input:process.stdin,crlfDelay:Infinity})) {
  try { console.log(JSON.stringify(dispatch(JSON.parse(line)))); }
  catch(e) {console.log(JSON.stringify({bridgeError:String(e),stack:e.stack}));break;}
}
s?.free();
