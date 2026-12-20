"use strict";
(() => {
  const data = window.OW_REGISTER;
  if (!data) { document.querySelector("#dossier-list").textContent = "Gegevensbestand ontbreekt. Genereer data/register.js opnieuw."; return; }
  const $ = (s) => document.querySelector(s);
  const esc = (x) => String(x ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const norm = (x) => String(x).normalize("NFD").replace(/\p{Diacritic}/gu,"").toLowerCase();
  const validURL = (x) => { try { const u=new URL(x); return u.protocol==="https:" ? u.href : "#"; } catch { return "#"; } };
  const lookup = new Map(data.entries.map(e => [e.id,e]));
  const collectionLookup = new Map(data.collections.map(c => [c.id,c]));
  const fmtDate = s => new Intl.DateTimeFormat("nl-NL",{day:"numeric",month:"long",year:"numeric",timeZone:"UTC"}).format(new Date(s+"T00:00:00Z"));
  const state={view:"register",collection:"",selected:data.entries[0]?.id,detailOpen:false,visible:[]};
  const filters=["search","kind","status","quality","sort"];
  const status = e => '<span class="badge '+esc(e.execution.toLowerCase())+'">'+esc(data.statuses[e.execution])+'</span>';
  const type = e => '<span class="badge kind '+esc(e.kind)+'">'+esc(data.kinds[e.kind])+'</span>';
  const statusShort = e => data.statuses[e.execution];
  const quality = e => data.qualities[e.quality].label;
  const indexed = data.entries.map(e => ({e,search:norm(JSON.stringify(e)+" "+data.kinds[e.kind]+" "+statusShort(e)+" "+quality(e)+" "+collectionLookup.get(e.collection).name)}));
  $("#register-version").textContent=data.register_version;
  $("#snapshot").textContent=fmtDate(data.snapshot_date);
  for (const [select,options] of [["kind",data.kinds],["status",data.statuses],["quality",Object.fromEntries(Object.entries(data.qualities).map(([k,v])=>[k,v.label]))]]) {
    for(const [key,label] of Object.entries(options)) { const o=document.createElement("option");o.value=key;o.textContent=label;$("#"+select).append(o); }
  }
  function link(s) {
    return '<a class="source-link" href="'+esc(validURL(s.url))+'" target="_blank" rel="noopener noreferrer">'+esc(s.label)+' <span aria-hidden="true">↗</span>'+(s.path?'<small>'+esc(s.path)+(s.blob_sha?' · blob '+esc(s.blob_sha.slice(0,12))+'…':'')+'</small>':'')+'</a>';
  }
  function renderStats(){
    const notes={studies:"Deterministisch · uitgevoerd",cards:"27 primaire gevallen · gepland",skills:"Instructies · geen effectmeting",validation:"Softwarechecks + taakdoorlopen"};
    $("#stats").innerHTML=data.collections.map(c=>'<button type="button" class="stat" data-collection="'+esc(c.id)+'" aria-pressed="'+(state.collection===c.id)+'"><span>'+esc(c.name)+'</span><strong>'+data.entries.filter(e=>e.collection===c.id).length+'</strong><small>'+esc(notes[c.id]??c.description)+'</small></button>').join("");
  }
  function setView(view){
    state.view=view;
    for(const v of ["register","matrix","method","sources"]) $("#"+v+"-view").classList.toggle("hidden",v!==view);
    for(const a of document.querySelectorAll("nav [data-view]")) a.dataset.view===view?a.setAttribute("aria-current","page"):a.removeAttribute("aria-current");
    if(view==="matrix")renderMatrix();
    if(view==="method")renderMethod();
    if(view==="sources")renderSources();
  }
  function match(){
    const words=norm($("#search").value).trim().split(/\s+/).filter(Boolean);
    let list=indexed.filter(({e,search})=>(!state.collection||e.collection===state.collection)&&(!$("#kind").value||e.kind===$("#kind").value)&&(!$("#status").value||e.execution===$("#status").value)&&(!$("#quality").value||e.quality===$("#quality").value)&&words.every(w=>search.includes(w))).map(x=>x.e);
    if($("#sort").value==="latest") list.sort((a,b)=>b.date.localeCompare(a.date)||a.title.localeCompare(b.title,"nl"));
    if($("#sort").value==="name") list.sort((a,b)=>a.title.localeCompare(b.title,"nl"));
    return list;
  }
  function listItem(e){
    return '<button class="record" type="button" data-id="'+esc(e.id)+'" aria-current="'+(state.selected===e.id)+'"><div class="record-meta">'+type(e)+'<span class="record-version">v'+esc(e.version)+' · '+esc(fmtDate(e.date))+'</span></div><h3>'+esc(e.title)+'</h3><p>'+esc(e.subtitle)+'</p><div class="record-bottom">'+status(e)+'<span class="quality-mini">'+esc(quality(e))+'</span></div></button>';
  }
  function refresh({keep=false}={}){
    state.visible=match();
    if(!state.visible.some(e=>e.id===state.selected)&&!keep){state.selected=state.visible[0]?.id;state.detailOpen=false;}
    $("#result-count").textContent=state.visible.length+" van "+data.entries.length+" dossiers"+(state.collection?" · "+collectionLookup.get(state.collection).name:"");
    if(!state.visible.length) $("#dossier-list").innerHTML='<div class="empty-state"><h3>Geen dossiers gevonden</h3><p>Pas een zoekterm of filter aan.</p><button class="secondary" type="button" data-clear>Wis filters</button></div>';
    else if($("#sort").value==="collection") $("#dossier-list").innerHTML=data.collections.map(c=>{const rows=state.visible.filter(e=>e.collection===c.id);return rows.length?'<div class="group-title">'+esc(c.name)+' <span>'+rows.length+'</span></div>'+rows.map(listItem).join(""):"";}).join("");
    else $("#dossier-list").innerHTML=state.visible.map(listItem).join("");
    $("#export").disabled=!state.visible.length;
    renderStats();renderDetail();
  }
  const fields=[
    ["expectations","Verwachtingen","Verwachtingen niet afzonderlijk vastgelegd in de geraadpleegde bronnen.","expected"],
    ["observations","Observaties","Geen observaties van deze toets gepubliceerd.","observed"],
    ["interpretations","Interpretaties","Geen resultaatinterpretatie beschikbaar."],
    ["hypotheses","Hypothesen","Geen afzonderlijke hypothese opgenomen."],
    ["claims","Ondersteunde claims","Geen resultaatclaim: uitvoering of onderbouwing ontbreekt."],
    ["limitations","Beperkingen","Niet gespecificeerd in de geraadpleegde bron."],
    ["followup","Vervolgonderzoek","Geen vervolgonderzoek gespecificeerd."]
  ];
  const section=(id,title,content,cls="")=>'<section class="field-section '+cls+'" id="detail-'+id+'"><h3>'+title+'</h3>'+content+'</section>';
  const bullet=(items,placeholder)=>items.length?'<ul>'+items.map(x=>'<li>'+esc(x)+'</li>').join("")+'</ul>':'<p class="empty-field">'+esc(placeholder)+'</p>';
  const links=(items,placeholder)=>items.length?'<div class="link-list">'+items.map(link).join("")+'</div>':'<p class="empty-field">'+esc(placeholder)+'</p>';
  function renderDetail(){
    const container=$(".register-layout");
    container.classList.toggle("detail-open",state.detailOpen);
    const e=lookup.get(state.selected);
    if(!e){$("#dossier").innerHTML='<div class="empty-state">Kies een dossier uit het register.</div>';return;}
    const jump=[["expectations","Verwachtingen"],["observations","Observaties"],["claims","Claims"],["limitations","Beperkingen"],["code","Code"],["evidence","Runbewijs"],["followup","Vervolg"]];
    $("#dossier").innerHTML='<div class="mobile-back"><button type="button" data-back>← Terug naar resultaten</button></div><div class="detail-header"><p class="eyebrow">'+esc(collectionLookup.get(e.collection).name)+' / '+esc(e.id)+'</p><h2>'+esc(e.title)+'</h2><p>'+esc(e.subtitle)+'</p><div class="detail-tags">'+type(e)+status(e)+'<span class="badge kind">v'+esc(e.version)+'</span></div></div>'+
      '<div class="meta-grid"><div><span class="small-label">Publicatiedatum</span><strong>'+esc(fmtDate(e.date))+'</strong></div><div><span class="small-label">Uitvoeringsstatus / oordeel</span><strong>'+esc(statusShort(e))+' · '+esc(e.verdict??"Geen overkoepelend verdict")+'</strong></div></div>'+
      '<div class="detail-body"><div class="evidence-note"><strong>'+esc(quality(e))+'</strong><p>'+esc(e.quality_note)+'</p><p style="margin-top:7px">'+esc(e.assessment)+'</p></div><div class="detail-nav" aria-label="Dossieronderdelen">'+jump.map(([id,label])=>'<button type="button" data-jump="'+id+'">'+label+'</button>').join("")+'</div>'+
      fields.filter(x=>x[0]!=="followup").map(([key,title,empty,cls])=>section(key,title,bullet(e[key],empty),cls)).join("")+
      section("code","Code en reproduceerbaarheid",links(e.code,"Geen uitvoerbare code gelinkt in dit dossier."))+
      section("evidence","Runbewijs en resultaatbronnen",links(e.evidence,e.execution==="NOT_EXECUTED"?"Geen runbewijs voor deze onuitgevoerde toets. Een voorbeeld of leeg sjabloon telt niet als bewijs.":"Geen resultaatbron gelinkt."))+
      section("followup","Vervolgonderzoek",bullet(e.followup,"Geen vervolgonderzoek gespecificeerd."))+
      section("versions","Versies",e.versions.length?e.versions.map(v=>'<div class="version-row"><strong>v'+esc(v.version)+'</strong><span>'+esc(v.note)+(v.url?' · <a target="_blank" rel="noopener noreferrer" href="'+esc(validURL(v.url))+'">Open versie ↗</a>':'')+'</span></div>').join(""):'<p class="empty-field">Releaseversie v'+esc(e.version)+'; geen oudere versie opgenomen.</p>')+
      section("sources","Primaire bronnen",links(e.sources,"Geen primaire bron."))+
      section("related","Gerelateerde dossiers",'<div class="related-list">'+e.related.filter(id=>lookup.has(id)).map(id=>'<a href="#dossier/'+esc(id)+'">'+esc(lookup.get(id).title)+'</a>').join("")+'</div><div class="tag-row">'+e.tags.map(t=>'<button type="button" class="tag" data-tag="'+esc(t)+'">'+esc(t)+'</button>').join("")+'</div>')+
      '</div>';
  }
  function renderMatrix(){
    $("#matrix").innerHTML='<div class="table-wrap" tabindex="0" role="region" aria-label="Statusmatrix, horizontaal scrollbaar"><table><thead><tr><th>Dossier</th><th>Type</th><th>Uitvoering</th><th>Bewijskwaliteit</th><th>Verdict</th><th>Runbewijs / resultaatbron</th></tr></thead><tbody>'+data.entries.map(e=>'<tr><td><a href="#dossier/'+esc(e.id)+'">'+esc(e.title)+'</a><span class="record-version">v'+esc(e.version)+' · '+esc(e.date)+'</span></td><td>'+type(e)+'</td><td>'+status(e)+'</td><td>'+esc(quality(e))+'</td><td>'+esc(e.verdict??"—")+'</td><td>'+(e.evidence.length?e.evidence.length+' link(s)':'—')+'</td></tr>').join("")+'</tbody></table></div><p class="matrix-caption">Een streep betekent geen verdict of geen gekoppelde resultaatbron. PASS bij regressietests geldt alleen de geteste softwareasserties. Een rapportlink is niet automatisch primair runbewijs.</p>';
  }
  function renderMethod(){
    $("#method").innerHTML='<div class="method-grid"><article class="method-card"><h3>Uitvoering ≠ verdict</h3><ul><li><b>Uitgevoerd:</b> de bron rapporteert een uitvoering.</li><li><b>Niet uitgevoerd:</b> specificatie of nog niet uitgevoerde gecontroleerde gedragsevaluatie.</li><li><b>Onbekend:</b> uitvoering niet vastgesteld.</li></ul></article><article class="method-card"><h3>Oordelen per criterium</h3><ul><li><b>PASS:</b> alle vereiste uitkomsten onafhankelijk bevestigd binnen scope.</li><li><b>FAIL:</b> geverifieerde overtreding van een criterium.</li><li><b>UNVERIFIED:</b> bewijs onvoldoende om de uitkomst vast te stellen.</li><li><b>Geen verdict:</b> bij plannen of wanneer geen overkoepelend oordeel gepubliceerd is.</li></ul></article><article class="method-card wide"><h3>Bewijskwaliteit · beschrijvende categorieën</h3><p>Geen numerieke rangscore: categorieën benoemen welk bewijs beschikbaar is, niet hoeveel waarheid een claim bezit.</p>'+Object.values(data.qualities).map(q=>'<div class="quality-definition"><strong>'+esc(q.label)+'</strong><p>'+esc(q.description)+'</p></div>').join("")+'</article><article class="method-card"><h3>Vijf gescheiden kennisvelden</h3><p><b>Verwachting</b> vóór de toets (retrospectief markeren); <b>observatie</b> wat geregistreerd is; <b>interpretatie</b> mogelijke betekenis; <b>hypothese</b> toetsbare verklaring; <b>claim</b> wat het bewijs binnen scope draagt. Een lege inbox zegt niets over oorzaak zonder receiverbewijs.</p></article><article class="method-card"><h3>De afbakening van dit register</h3><p>'+esc(data.scope)+'</p><p>Bronresultaten zijn overgenomen, niet opnieuw gemeten bij het bouwen van de website. Voor voorgestelde vervolgproeven is een volgende versie met eigen runbewijs nodig.</p></article><article class="method-card wide"><h3>Invarianten</h3><p class="mono">Capability ≠ Standing · Standing ≠ Authority · Evidence ≠ Warrant · GateCommit ≠ EffectCommit · STOP_COMMAND ≠ STOP_EFFECT · Observation ≠ Record ≠ Interpretation ≠ Authority</p></article></div>';
  }
  function renderSources(){
    $("#sources").innerHTML='<div class="source-grid">'+data.collections.map(c=>'<article class="source-card"><h3>'+esc(c.name)+'</h3><p>'+esc(c.description)+'</p><div class="link-list">'+c.sources.map(link).join("")+'</div></article>').join("")+'</div><div class="source-manifest"><h3>Bronmanifest · '+data.source_manifest.length+' gelezen bestanden</h3><p class="footnote">Een Git-blob SHA identificeert de gelezen bestandsinhoud; het is geen oordeel over feitelijke juistheid. Bij links zonder SHA is alleen de verwijzing uit een gelezen bron overgenomen.</p><div class="link-list">'+data.source_manifest.map(s=>'<a href="'+esc(validURL(s.url))+'" class="source-link" target="_blank" rel="noopener noreferrer">'+esc(s.path)+' ↗<small>'+esc(s.blob_sha??"Niet vastgesteld")+'</small></a>').join("")+'</div></div>';
  }
  function reset(){
    for(const k of filters) $("#"+k).value=k==="sort"?"collection":"";
    state.collection="";state.detailOpen=false;refresh();
    if(location.hash!=="#register")history.replaceState(null,"","#register");
  }
  function navigate(){
    let hash; try { hash=decodeURIComponent(location.hash.slice(1)); } catch { hash="register"; }
    if(hash.startsWith("dossier/")&&lookup.has(hash.slice(8))){
      const id=hash.slice(8);
      if(!match().some(e=>e.id===id)){for(const k of filters)$("#"+k).value=k==="sort"?"collection":"";state.collection="";}
      state.selected=id;state.detailOpen=true;setView("register");refresh({keep:true});
      requestAnimationFrame(()=>{$("#dossier").focus({preventScroll:true});$("#dossier").scrollIntoView({block:"start",behavior:"instant"});});
    } else {
      state.detailOpen=false;setView(["register","matrix","method","sources"].includes(hash)?hash:"register");refresh();
    }
  }
  function download(entries){
    const payload={...data,selection:{count:entries.length,total:data.entries.length},entries};
    const url=URL.createObjectURL(new Blob([JSON.stringify(payload,null,2)+"\n"],{type:"application/json"}));
    const a=document.createElement("a");a.href=url;a.download="open-workbench-selectie.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),2000);
  }
  for(const k of filters) $("#"+k).addEventListener(k==="search"?"input":"change",()=>{state.detailOpen=false;refresh();history.replaceState(null,"","#register");});
  $("#clear").addEventListener("click",reset);
  $("#export").addEventListener("click",()=>download(state.visible));
  $("#matrix-export").addEventListener("click",()=>download(data.entries));
  for(const a of document.querySelectorAll("[data-download-register]")) a.addEventListener("click",ev=>{ev.preventDefault();download(data.entries);});
  document.addEventListener("click",ev=>{
    const btn=ev.target.closest("button");if(!btn)return;
    if(btn.dataset.collection){state.collection=state.collection===btn.dataset.collection?"":btn.dataset.collection;state.detailOpen=false;setView("register");history.replaceState(null,"","#register");refresh();$("#register-view").scrollIntoView({block:"start"});}
    else if(btn.dataset.id){const target="#dossier/"+btn.dataset.id;if(location.hash===target)navigate();else location.hash=target;}
    else if(btn.hasAttribute("data-back")){state.detailOpen=false;history.replaceState(null,"","#register");refresh();$("#dossier-list").scrollIntoView({block:"start"});}
    else if(btn.hasAttribute("data-clear"))reset();
    else if(btn.dataset.tag){reset();$("#search").value=btn.dataset.tag;refresh();$("#register-view").scrollIntoView({block:"start"});}
    else if(btn.dataset.jump)$("#detail-"+btn.dataset.jump)?.scrollIntoView({block:"start"});
  });
  window.addEventListener("hashchange",navigate);
  navigate();
})();
