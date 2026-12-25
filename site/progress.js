'use strict';
// One IndexedDB document for this personal workspace. Use a single open tab.
const fresh=()=>({version:1,lessons:{},projects:{},drafts:{},notes:{},snippets:{},marks:{},help:{},reviews:{},events:[],target:60,light:false,current:''});
let db, P=fresh(),session=Date.now();
const iso=(d=new Date())=>new Date(+d-d.getTimezoneOffset()*60000).toISOString().slice(0,10);
function plus(n,from=iso()){
  let d=new Date(from+'T12:00:00'); d.setDate(d.getDate()+n);return iso(d);
}
function openStore(){
  return new Promise((ok,fail)=>{
    let req=indexedDB.open('python-learning-venkat',1);
    req.onupgradeneeded=()=>req.result.createObjectStore('profile');
    req.onerror=()=>fail(req.error);
    req.onsuccess=()=>{
      db=req.result;
      const read=db.transaction('profile').objectStore('profile').get('me');
      read.onerror=()=>fail(read.error);
      read.onsuccess=()=>{if(read.result)P=read.result;ok()};
    };
  });
}
function save(value=P){
  if(!db)return Promise.resolve();
  return new Promise((ok,fail)=>{
    const t=db.transaction('profile','readwrite');
    t.oncomplete=ok;t.onabort=()=>fail(t.error||Error('Storage write failed'));
    t.objectStore('profile').put(value,'me');
  });
}
function log(kind,id,lesson,result,detail=''){
  P.events.push({kind,id,lesson,result,detail,day:iso(),time:Date.now(),session,assistance:P.help[id]||''});
  return save();
}
const safeKey=k=>typeof k==='string'&&/^[a-zA-Z0-9_-]*$/.test(k)&&!(k in Object.prototype);
function validateProfile(p){
  if(!p||p.version!==1||![30,60,90,120].includes(p.target)||typeof p.light!=='boolean'||!safeKey(p.current)||!Array.isArray(p.events))throw Error('Unrecognised backup');
  for(let name of ['lessons','projects','drafts','notes','snippets','marks','help','reviews']){
    const map=p[name];
    if(!map||Array.isArray(map)||typeof map!=='object')throw Error('Missing '+name);
    for(let [key,v] of Object.entries(map)){
      if(!safeKey(key)||(name==='reviews'?!(v&&Number.isInteger(v.step)&&v.step>=0&&v.step<=5&&Number.isFinite(Date.parse(v.start+'T12:00:00'))):typeof v!=='string'))throw Error('Invalid '+name);
    }
  }
  for(let e of p.events)if(!e||!['lesson','project','time','quiz','prediction','submit','interview','review','run'].includes(e.kind)||!safeKey(e.id)||!safeKey(e.lesson)||!Number.isFinite(e.time)||!Number.isFinite(Date.parse(e.day+'T12:00:00'))||typeof e.detail!=='string'||e.kind==='time'&&!Number.isFinite(e.result))throw Error('Invalid event');
  return p;
}
async function replaceProfile(p){
  validateProfile(p);await save(p);P=p;
}
function resetTopic(key){
  for(let map of [P.lessons,P.reviews,P.drafts,P.help])for(let i in map)if(i===key||i.startsWith(key+'-'))delete map[i];
  P.events=P.events.filter(e=>e.lesson!==key);
  if(P.current===key)P.current='';
  return save();
}
function statistics(){
  let solved=new Set(), independent=new Set(), wrong=new Map(), errors=new Map(), counts={},times={},seconds=0,total=0,correct=0;
  for(let e of P.events){
    counts[e.day]=(counts[e.day]||0)+1;
    if(e.kind==='time'){times[e.day]=(times[e.day]||0)+e.result;seconds+=e.result}
    if(e.kind==='submit'&&e.result){solved.add(e.id);if(!e.assistance)independent.add(e.id)}
    if(['quiz','prediction'].includes(e.kind)){total++;if(e.result)correct++}
    if(['submit','quiz','prediction','interview'].includes(e.kind)){
      if(e.result)wrong.delete(e.id);
      else {wrong.set(e.id,e);errors.set(e.lesson,(errors.get(e.lesson)||0)+1)}
    }
  }
  let best=0,run=0,last='';
  for(let d of Object.keys(counts).sort()){run=last===plus(-1,d)?run+1:1;best=Math.max(best,run);last=d}
  const done=lessons.filter(l=>P.lessons[l.id]==='done').length;
  const next=lessons.find(l=>!P.lessons[l.id])||lessons.find(l=>P.lessons[l.id]==='skip')||lessons.at(-1);
  const weak=[...new Set([...wrong.values()].map(e=>e.lesson))].sort((a,b)=>errors.get(b)-errors.get(a));
  return {solved,independent,wrong,errors,weak,counts,times,seconds,total,correct,accuracy:total?Math.round(correct/total*100):0,best,streak:last>=plus(-1)?run:0,done,next};
}
