'use strict';
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const glyphs=[
'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
'M3 5l6-2 6 2 6-2v16l-6 2-6-2-6 2zM9 3v16m6-14v16',
'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14',
'M12 2l9 5v10l-9 5-9-5V7zM8 10l3 2-3 2m5 0h3',
'M7 7l-5 5 5 5m10-10 5 5-5 5M14 4l-4 16',
'M8 3h8m-6 0v7L4 20h16l-6-10V3M8 14h8',
'M2 6h8l2 2h10v12H2zM2 6V4h7l2 2',
'M9 5H5v16h14V5h-4M9 3h6v4H9zM8 14l3 3 5-6',
'M4 4h16v13H9l-5 4zM8 9h8m-8 4h5',
'M4 4v6h6M4 10a9 9 0 1 1 0 5M12 7v5l3 2',
'M5 3h11l4 4v14H5zM9 11h7m-7 4h7M15 3v5h5',
'M4 5h10M4 5v16h15V11M9 16l1-4L19 3l3 3-9 9z',
'M6 3h12v18l-6-4-6 4z',
'M12 3a9 9 0 1 1-.01 0M12 8v5m0 3v.1',
'M4 20v-7m7 7V4m7 7V9',
'M3 7h5m4 0h9M3 17h10m4 0h4M8 5h4v4H8zm5 10h4v4h-4z'];
const icon=i=>'<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+glyphs[i]+'"/></svg>';
const routes='home roadmap lessons practice playground lab projects assessments interview revision sheets notes bookmarks mistakes analytics settings'.split(' ');
const labels=['Dashboard','Learning Roadmap','Python Lessons','Practice Arena','Python Playground','Data Engineering Lab','Projects','Assessments','Interview Preparation','Revision Centre','Python Cheat Sheets','My Notes','Bookmarks','Mistake Notebook','Progress Analytics','Settings'];
const lesson=k=>lessons.find(l=>l.id===k),task=k=>exercises.find(x=>x.id===k);
const link=(path,label,cls='')=>`<a class="${cls}" href="#${esc(path)}">${label}</a>`;
const button=(text,action,arg='',cls='')=>`<button class="${cls}" data-action="${action}" data-key="${esc(arg)}">${text}</button>`;
const card=(title,body,cls='')=>`<section class="panel ${cls}"><h3>${title}</h3>${body}</section>`;
const row=(path,title,info='',end='→')=>link(path,`<div><b>${esc(title)}</b><small>${esc(info)}</small></div><em>${esc(end)}</em>`,'row');
const code=s=>`<pre>${esc(s)}</pre>`;
const small=s=>`<p class="sub">${esc(s)}</p>`;
const tag=s=>`<span class="tag">${esc(s)}</span>`;
const bar=n=>`<progress max="100" value="${Math.min(100,n)}"></progress>`;
const lessonRow=l=>row('lessons/'+l.id,l.title,'Phase '+l.phase+' · '+l.minutes+' min',P.lessons[l.id]||'→');
const taskRow=x=>row('practice/'+x.id,x.prompt,x.level+' · '+lesson(x.lesson).title,S.solved.has(x.id)?'✓':'→');
function download(name,body){
  let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([body],{type:'text/plain'}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
}
let timer;
function notice(s){$('message').textContent=s;clearTimeout(timer);timer=setTimeout(()=>$('message').textContent='',4200)}
let page,id,mode,S,topic='',query='';
const actions={};
document.addEventListener('click',async e=>{
  const b=e.target.closest('[data-action]');
  if(b)try{await actions[b.dataset.action](b.dataset.key,b)}catch(err){notice(err.message)}
});
window.addEventListener('unhandledrejection',e=>notice(e.reason?.message||'Could not save progress'));
function renderNavigation(){
  $('sidebar').innerHTML=`<a class="brand" href="#home"><span class="logo">&gt;_</span><div>Python <strong>Learning</strong></div></a>`+
    labels.map((label,i)=>([0,3,9,14].includes(i)?'<h5>'+({0:'Learning',3:'Hands-on',9:'Library',14:'Personal'})[i]+'</h5>':'')+link(routes[i],icon(i)+label,page===routes[i]?'active':'')).join('')+
    '<footer><i></i> Local workspace</footer>';
  $('section').textContent=labels[routes.indexOf(page)]||'Search';
  document.body.classList.toggle('light',P.light);
}
function metrics(){
  return '<div class="metrics">'+[['Lessons completed',S.done,' / '+lessons.length,2],['Problems solved',S.solved.size,' / '+exercises.length,4],['Assessment accuracy',S.accuracy+'%','',7],['Learning streak',S.streak,' days',14]].map(([t,v,s,i])=>`<div class="panel"><span class="tile">${icon(i)}</span><div>${t}<strong>${v}<small>${s}</small></strong></div></div>`).join('')+'</div>';
}
function estimate(){
  if(S.done===lessons.length)return 'Course complete';
  if(!S.done)return 'Complete a lesson for a finish estimate.';
  const first=P.events.find(e=>e.kind==='lesson'&&e.result==='done');
  const elapsed=1+(Date.parse(iso())-Date.parse(first?.day||iso()))/86400000;
  return 'Estimated finish · '+plus(Math.ceil((lessons.length-S.done)*elapsed/S.done))+' at your current pace';
}
function charts(){
  let pct=Math.round(S.done*100/lessons.length);
  return `<div class="grid">${card('Weekly progress',`<small>${(S.seconds/3600).toFixed(2)} total hours · Longest streak ${S.best} days</small><div class="week">${Array.from({length:7},(_,i)=>{let d=plus(i-6),m=(S.times[d]||0)/60;return `<div title="${m.toFixed(1)} minutes"><div><i style="height:${Math.min(100,m/P.target*100)}%"></i></div>${new Date(d+'T12:00').toLocaleDateString('en',{weekday:'short'})}</div>`}).join('')}</div>`)}
  ${card('Course progress',`<h2>${pct}%</h2>${bar(pct)}<p>${S.done} lessons complete · ${projects.filter(p=>P.projects[p.id]==='done').length} / 10 projects</p><small>${estimate()}</small>${link('analytics','View analytics →','more')}`)}
  </div>`;
}
function activity(){
 return card('Learning activity',`<div class="calendar">${Array.from({length:364},(_,i)=>{let d=plus(i-363);return `<i class="c${Math.min(4,S.counts[d]||0)}" title="${d} · ${S.counts[d]||0} study events"></i>`}).join('')}</div><small>Last 52 weeks · Each column is one week. Brighter squares indicate more activity.</small>`)+
 card('Recent activity',P.events.filter(e=>e.kind!=='time').slice(-6).reverse().map(e=>row(e.lesson?'lessons/'+e.lesson:e.kind==='project'?'projects/'+e.id:'playground',lesson(e.lesson)?.title||e.id,e.day+' · '+e.kind,typeof e.result==='boolean'?e.result?'Passed':'Retry':'→')).join('')||small('Run a program or complete a lesson to start your history.'));
}
function dashboard(){
 let l=lesson(P.current);
 if(!l||P.lessons[l.id])l=S.next;
 const minutes=Math.floor((S.times[iso()]||0)/60),pct=Math.min(100,minutes*100/P.target);
 let picks=[...new Set([...S.weak,l.id,S.next.id])].flatMap(i=>exercises.filter(x=>x.lesson===i&&!S.solved.has(x.id))).slice(0,3);
 return `<div class="intro"><div><h1>Welcome back, Venkatesh</h1><p>${new Date().toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric'})}</p></div>${link('roadmap',icon(1)+' Learning roadmap','button')}</div>
 <div class="heroGrid"><section class="hero"><div class="heroText"><h5>Phase ${l.phase} &nbsp; / &nbsp; ${esc(phases[l.phase-1])}</h5><h2>${esc(l.title)}</h2><p>Lesson ${lessons.indexOf(l)+1} &nbsp; · &nbsp; ${l.minutes} min</p>${link('lessons/'+l.id,'Continue Learning &nbsp; →','primary button')}</div><img src="stack.svg" alt=""></section>
 ${card("Today's target",`<div class="ring" style="--pct:${pct}%"><div><b>${minutes}<small> / ${P.target}</small></b>minutes</div></div>${link('settings','Edit target','more')}`,'target')}</div>
 ${metrics()}${charts()}<div class="grid">${card('Up next',lessons.slice(lessons.indexOf(l)+1).filter(x=>!P.lessons[x.id]).slice(0,3).map(lessonRow).join('')||link('revision','Review past lessons'))}
 ${card('Recommended practice',picks.map(taskRow).join('')||link('practice','Explore practice'))}
 ${card('Topics to revisit',S.weak.slice(0,4).map(lesson).filter(Boolean).map(lessonRow).join('')||small('No outstanding mistakes.'))}
 ${card('Project status',projects.map(p=>row('projects/'+p.id,p.title,'',P.projects[p.id]||'New')).join(''),'scroll')}</div>${activity()}`;
}
function render(){
  closeEditor();clearInterval(clockId);
  [page,id,mode]=location.hash.slice(1).split('/');
  page=page||'home';S=statistics();topic='';renderNavigation();
  const screens={home:dashboard,analytics,roadmap,lessons:lessonPage,practice:practicePage,playground:()=>editor(),lab,projects:projectPage,assessments,interview,revision,sheets,notes,bookmarks,mistakes,settings,search:searchPage};
  $('view').innerHTML=(page!=='home'&&labels[routes.indexOf(page)]?'<h1>'+labels[routes.indexOf(page)]+'</h1>':'')+(Object.hasOwn(screens,page)?screens[page]:dashboard)();
  if($('source'))mountEditor();
}
function refresh(){let y=scrollY;render();scrollTo(0,y)}
$('menu').onclick=()=>document.body.classList.toggle('toggle');
$('palette').onclick=()=>{P.light=document.body.classList.toggle('light');save()};
$('query').oninput=e=>{query=e.target.value;if(page==='search')render();else location.hash='search'};
document.addEventListener('keydown',e=>{if(e.key==='/'&&!/INPUT|TEXTAREA|SELECT/.test(e.target.tagName)&&!e.target.isContentEditable){e.preventDefault();$('query').focus()}});
let active=Date.now(),tick=Date.now();
for(let key of ['keydown','pointerdown','scroll','mousemove','visibilitychange'])document.addEventListener(key,()=>{active=Date.now()});
window.addEventListener('DOMContentLoaded',async()=>{
  try{await openStore()}catch(e){
    const warning=document.createElement('p');
    warning.textContent='Storage is unavailable. This preview lasts until you reload. Use Settings to export before leaving.';
    $('shell').insertBefore(warning,$('view'));
  }
  render();
  window.onhashchange=()=>{if(innerWidth<900)document.body.classList.remove('toggle');render();scrollTo(0,0)};
  setInterval(()=>{
    const now=Date.now(),elapsed=Math.floor((now-tick)/1000);tick=now;
    if(!document.hidden&&document.hasFocus()&&now-active<120000&&elapsed>0&&elapsed<=30){
      log('time',page,topic,elapsed);
      if(page==='home'||page==='analytics')refresh();
    }
  },15000);
});
