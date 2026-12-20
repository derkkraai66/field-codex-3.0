"use strict";
(() => {
  const d=window.OW_REGISTER;
  const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
  if(!d){$("#detail").textContent="Gegevensbestand ontbreekt. Open de uitgepakte map of bouw register.js opnieuw.";return;}
  const rec=d.records, byId=new Map(rec.map(r=>[r.id,r]));
  const state={page:"register",group:"",type:"",status:"",quality:"",version:"",query:"",selected:rec[0]?.id||"",showDetail:false,matrixGroup:""};
  const mk=(tag,cls="",value="")=>{let e=document.createElement(tag);if(cls)e.className=cls;if(value!=="")e.textContent=value;return e};
  const append=(el,children)=>{children.forEach(c=>el.append(c));return el};
  const btn=(label,cls,act)=>{let b=mk("button",cls,label);b.type="button";b.addEventListener("click",act);return b};
  const chip=r=>mk("span","chip "+r.status,d.statuses[r.status]);
  const fmtDate=s=>{if(!s)return "Niet vermeld";return new Date(s+"T12:00:00Z").toLocaleDateString("nl-NL",{day:"numeric",month:"short",year:"numeric",timeZone:"UTC"})};
  const norm=s=>String(s).normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
  const searchIndex=new Map(rec.map(r=>[r.id,norm(JSON.stringify(r)+" "+[d.types[r.type],d.groups[r.group],d.statuses[r.status],d.qualities[r.quality].label].join(" "))]));
  function optionList(selector, values){const el=$(selector);for(const [v,t] of Object.entries(values)){let op=mk("option","",t);op.value=v;el.append(op)}}
  optionList("#type",d.types);optionList("#status",d.statuses);optionList("#quality",Object.fromEntries(Object.entries(d.qualities).map(([k,v])=>[k,v.label])));optionList("#version",Object.fromEntries([...new Set(rec.map(r=>r.version))].sort().map(v=>[v,"v"+v])));optionList("#matrix-group",d.groups);
  $("#register-version").textContent=d.registerVersion;
  function getMatches(){const tokens=norm(state.query).trim().split(/\s+/).filter(Boolean);return rec.filter(r=>(!state.group||r.group===state.group)&&(!state.type||r.type===state.type)&&(!state.status||r.status===state.status)&&(!state.quality||r.quality===state.quality)&&(!state.version||r.version===state.version)&&tokens.every(t=>searchIndex.get(r.id).includes(t)))}
  function writeHash(hash){if(location.hash!=="#"+hash)history.replaceState(null,"","#"+hash)}
  function resetFilters(){Object.assign(state,{group:"",type:"",status:"",quality:"",version:"",query:""});syncFilters()}
  function syncFilters(){for(const k of ["type","status","quality","version","query"])$("#"+k).value=state[k]}
  function refreshNav(){
    $$(".nav").forEach(b=>{let a=b.dataset.page===state.page;b.classList.toggle("active",a);a?b.setAttribute("aria-current","page"):b.removeAttribute("aria-current")});
    const nav=$("#collection-nav");nav.replaceChildren();let items=[["","Alle dossiers"],...Object.entries(d.groups)];
    for(const [key,label] of items){let b=btn("", "collection",()=>{resetFilters();state.group=key;state.page="register";state.showDetail=false;writeHash("register");render()});b.classList.toggle("active",state.page==="register"&&state.group===key);if(state.page==="register"&&state.group===key)b.setAttribute("aria-current","true");append(b,[mk("span","",label),mk("b","",String(rec.filter(r=>!key||r.group===key).length))]);nav.append(b)}
  }
  function metrics(){const el=$("#metrics");el.replaceChildren();const counts=[
    ["","Dossiers in het register",rec.length],["executed","Uitgevoerd · bronmelding",rec.filter(r=>r.status==="executed").length],["not-executed","Niet uitgevoerde specificaties",rec.filter(r=>r.status==="not-executed").length],["not-applicable","Skill-instructies",rec.filter(r=>r.status==="not-applicable").length]];
    for(const [status,label,num] of counts){let b=btn("","metric",()=>{resetFilters();state.status=status;syncFilters();state.showDetail=false;writeHash("register");render()});b.classList.toggle("selected",!!status&&state.status===status);b.setAttribute("aria-label",num+" "+label+"; filter dossiers");append(b,[mk("strong","",String(num)),mk("span","",label)]);el.append(b)}
  }
  function safeLink(l){let a=mk("a","source-link");try{const u=new URL(l.url);if(u.protocol!=="https:")throw Error("protocol");a.href=u.href;a.target="_blank";a.rel="noopener noreferrer";}catch{a.removeAttribute("href");}append(a,[mk("span","",l.label),mk("span","","↗")]);return a}
  function section(title, content, empty, cls=""){
    let s=mk("section","data-section "+cls+(content.length?"":" empty"));s.append(mk("h3","",title));
    if(!content.length)s.append(mk("p","",empty));else{let ul=mk("ul");for(const t of content)ul.append(mk("li","",t));s.append(ul)}return s;
  }
  function links(title,content,empty){let s=mk("section","data-section"+(content.length?"":" empty"));s.append(mk("h3","",title));if(!content.length)s.append(mk("p","",empty));else for(const l of content)s.append(safeLink(l));return s}
  function showRecord(id,{mobileScroll=true,resetIfHidden=false}={}){
    if(!byId.has(id))return;
    if(resetIfHidden&&!getMatches().some(r=>r.id===id))resetFilters();
    Object.assign(state,{page:"register",selected:id,showDetail:true});writeHash("dossier/"+id);render();
    if(mobileScroll){$("#detail").focus({preventScroll:true});if(window.matchMedia("(max-width: 600px)").matches || $("#detail").getBoundingClientRect().top < 0)$("#detail").scrollIntoView({block:"start",behavior:"instant"});}
  }
  function renderDetail(r){let el=$("#detail");el.replaceChildren();if(!r){el.append(mk("div","empty-state","Geen dossier geselecteerd. Pas de filters aan."));return;}
    const top=mk("div","detail-top"), back=btn("← Terug naar dossiers","text-btn mobile-back",()=>{state.showDetail=false;writeHash("register");render();$("#query").focus()});top.append(back);
    const meta=mk("div","meta-row");append(meta,[chip(r),mk("span","version-label","v"+r.version+" · "+fmtDate(r.date))]);top.append(meta,mk("h2","",r.title),mk("p","",r.summary));
    const grid=mk("div","detail-meta");
    for(const [label,value] of [["Collectie",d.groups[r.group]],["Type",d.types[r.type]],["Bewijskwaliteit",d.qualities[r.quality].label],["Oordeel",r.verdict||"Geen algemeen verdict"]]){let box=mk("div");append(box,[mk("span","",label),mk("b","",value)]);grid.append(box)}
    top.append(grid,mk("p","quality-note",d.qualities[r.quality].description));
    const actions=mk("div","detail-actions");let copy=btn("Kopieer dossierlink","text-btn",async()=>{const url=location.href.split("#")[0]+"#dossier/"+r.id;try{await navigator.clipboard.writeText(url);copy.textContent="Link gekopieerd";}catch{const inp=mk("input");inp.value=url;actions.append(inp);inp.select();try{if(document.execCommand("copy"))copy.textContent="Link gekopieerd";else copy.textContent="Selecteer de link";}catch{copy.textContent="Selecteer de link";}}});actions.append(copy);top.append(actions);el.append(top);
    let b=mk("div","detail-body");let q=mk("section","data-section");q.append(mk("h3","","Onderzoeksvraag"),mk("p","",r.question));b.append(q);
    b.append(section("Verwachtingen",r.expectations,"Geen verwachtingen opgenomen.","expected"),section("Observaties",r.observations,r.status==="not-executed"?"Niet uitgevoerd — er zijn geen observaties.":r.type==="skill"?"Niet van toepassing op deze instructie; zie gekoppelde checks.":"Geen observaties beschikbaar.",r.observations.length?"observed":""),section("Interpretaties",r.interpretations,"Geen resultaatinterpretatie opgenomen."),section("Hypothesen / mogelijke weerlegging",r.hypotheses,"Geen aanvullende hypothese opgenomen."),section("Claims",r.claims,r.status==="not-executed"?"Geen empirische claim: de teamregel is een te toetsen hypothese.":"Geen zelfstandige resultaatclaim opgenomen."),section("Beperkingen",r.limitations,"Geen beperkingen opgenomen."));
    b.append(links("Code & reproductie",r.code,"Geen uitvoerbare code voor dit dossier gepubliceerd of opgenomen."),links("Runbewijs / resultaatbronnen",r.evidence,r.status==="not-executed"?"Geen runbewijs — niet uitgevoerd.":r.type==="skill"?"Geen zelfstandig runbewijs; zie gekoppelde releasechecks.":"Geen zelfstandig runbewijs opgenomen."),section("Vervolgonderzoek",r.followup,"Geen vervolgonderzoek opgenomen."),links("Bronlinks",r.sources,"Geen bronnen opgenomen."));
    if(r.related.length){let s=mk("section","data-section");s.append(mk("h3","","Gerelateerde dossiers"));let list=mk("div","related");for(const id of r.related){const other=byId.get(id);if(other)list.append(btn(other.title,"",()=>showRecord(id,{resetIfHidden:true})))}s.append(list);b.append(s)}
    el.append(b);
  }
  function renderRegister(){
    metrics();let matches=getMatches();$("#results").textContent=matches.length+" van "+rec.length;
    $("#group-label").textContent=state.group?d.groups[state.group]:"Alle collecties";
    if(!matches.some(r=>r.id===state.selected)){state.selected=matches[0]?.id||"";state.showDetail=false;}
    $(".workspace").classList.toggle("show-detail",state.showDetail);
    let list=$("#records");list.replaceChildren();
    for(const r of matches){let row=btn("","record",()=>showRecord(r.id));row.classList.toggle("active",r.id===state.selected);row.setAttribute("aria-pressed",String(r.id===state.selected));let meta=mk("div","meta-row");meta.append(chip(r),mk("span","version-label","v"+r.version));row.append(mk("div","record-title",r.title),mk("div","record-summary",r.summary),meta);list.append(row)}
    if(!matches.length){let msg=mk("div","empty-state","Geen dossiers gevonden. Probeer andere zoektermen of wis de filters.");list.append(msg)}
    renderDetail(byId.get(state.selected));
  }
  function renderMatrix(){
    let rows=rec.filter(r=>!state.matrixGroup||r.group===state.matrixGroup), t=$("#matrix");t.replaceChildren();$("#matrix-count").textContent=rows.length+" dossiers";
    for(const r of rows){let tr=mk("tr");let name=mk("td");name.append(btn(r.title,"",()=>{resetFilters();showRecord(r.id)}));tr.append(name,mk("td","","v"+r.version),mk("td","",d.types[r.type]));let st=mk("td");st.append(chip(r));tr.append(st,mk("td","",d.qualities[r.quality].label));let ev=mk("td");ev.textContent=r.verdict|| (r.evidence.length?r.evidence.length+" resultaatlink"+(r.evidence.length===1?"":"s"):(r.type==="specification"?"Geen · voorstel":"Geen zelfstandig"));tr.append(ev);t.append(tr)}
  }
  function renderMethod(){let q=$("#quality-guide");q.replaceChildren();for(const v of Object.values(d.qualities))q.append(mk("dt","",v.label),mk("dd","",v.description));let n=$("#notes");n.replaceChildren();for(let x of d.notes)n.append(mk("li","",x));let s=$("#source-table");s.replaceChildren();for(const x of d.sources){let b=mk("div","source-entry"), a=mk("a","",x.path);a.href=x.url;a.target="_blank";a.rel="noopener noreferrer";b.append(a,mk("code","",x.blob_sha),mk("small","","Git blob-SHA bij raadpleging"));s.append(b)}}
  function render(){for(const p of ["register","matrix","method"])$("#"+p+"-page").hidden=p!==state.page;$("#page-name").textContent={register:"Onderzoeksregister",matrix:"Statusmatrix",method:"Bewijs & methodiek"}[state.page];refreshNav();if(state.page==="register")renderRegister();else if(state.page==="matrix")renderMatrix();else renderMethod();}
  function readHash(){const hash=location.hash.slice(1);if(hash.startsWith("dossier/")&&byId.has(hash.slice(8))){resetFilters();state.page="register";state.selected=hash.slice(8);state.showDetail=true;}else if(["matrix","method","register"].includes(hash)){state.page=hash;state.showDetail=false;} else {state.page="register";state.showDetail=false;}render()}
  for(const k of ["type","status","quality","version","query"]){$("#"+k).addEventListener(k==="query"?"input":"change",e=>{state[k]=e.target.value;state.showDetail=false;writeHash("register");renderRegister();})}
  $("#reset").addEventListener("click",()=>{resetFilters();state.showDetail=false;writeHash("register");render()});
  $$(".nav").forEach(b=>b.addEventListener("click",()=>{state.page=b.dataset.page;state.showDetail=false;writeHash(state.page);render()}));
  $("#matrix-group").addEventListener("change",e=>{state.matrixGroup=e.target.value;renderMatrix()});
  $("#export").addEventListener("click",()=>{const blob=new Blob([JSON.stringify(d,null,2)+"\n"],{type:"application/json"}), a=mk("a");a.href=URL.createObjectURL(blob);a.download="open-workbench-register.json";document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),1000)});
  window.addEventListener("hashchange",readHash);
  readHash();
})();
