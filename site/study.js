'use strict';
const lessonTasks=l=>exercises.filter(x=>x.lesson===l.id);
const byPhase=n=>lessons.filter(l=>l.phase===n);
const tally=n=>byPhase(n).filter(l=>P.lessons[l.id]==='done').length;
const phaseName=n=>'Phase '+n+' · '+phases[n-1];
const list=(values,fn,msg='No matches yet.')=>values.map(v=>fn(v)).join('')||small(msg);
const menuLinks=(items,active)=>'<div class="actions">'+items.map(([to,text])=>link(to,text,'button '+(to===active?'primary':''))).join('')+'</div>';
const question=k=>questions.find(q=>q.id===k);
const linksFor=l=>menuLinks([['assessments/'+l.id+'-q0','Knowledge check'],['assessments/'+l.id+'-p','Predict output'],['interview/'+l.id,'Interview'],['sheets/'+l.phase,'Cheat sheet']]);
const nativeLink='<a class="button" download href="native-lab.zip">↓ Native Python labs</a>';
function roadmap(){
  return small('Follow the sequence or open any topic. Skipping a lesson advances your plan without adding a completion.')+
    '<div class="grid">'+phases.map((name,i)=>{
      const group=byPhase(i+1),done=tally(i+1);
      return card(tag('Phase '+(i+1))+' '+name,bar(done/group.length*100)+small(done+' of '+group.length+' lessons · '+group.reduce((n,l)=>n+l.minutes,0)+' min')+
        link('lessons/'+(i+1),'Explore phase →','more')+small(group.map(l=>l.title).join(' · ')));
    }).join('')+'</div>';
}
function noteEditor(k){
  return card('Personal note',`<textarea id="note" aria-label="Personal note" rows="5" placeholder="Write a reminder, question or example…">${esc(P.notes[k]||'')}</textarea><div class="actions">${button('Save note','saveNote',k,'primary')}${button('Delete','deleteNote',k)}</div>`);
}
function lessonPage(){
  let l=lesson(id);
  if(!l){
    const n=Number(id);
    return (n?link('lessons','← All phases','more'):'')+phases.map((name,i)=>!n||n===i+1?card(phaseName(i+1),byPhase(i+1).map(lessonRow).join('')):'').join('');
  }
  topic=l.id;P.current=l.id;save();
  const tasks=lessonTasks(l),prev=lesson(l.prev),next=lessons[lessons.indexOf(l)+1];
  return `<article class="reading">
  <div class="actions">${link('lessons/'+l.phase,phaseName(l.phase))} ${tag(l.minutes+' min')} ${mark(id)} ${P.lessons[id]?tag(P.lessons[id]):''}</div>
  <h2>${esc(l.title)}</h2>
  <p>Prerequisite · ${prev?link('lessons/'+prev.id,esc(prev.title)):'None. Start here.'}</p>
  ${card('Learning objectives','<ul>'+tasks.slice(0,3).map(x=>'<li>'+esc(x.prompt)+'</li>').join('')+'</ul>')}
  ${card('How it works and why','<p>'+esc(l.concept)+'</p><h4>Syntax</h4><p>'+esc(l.syntax)+'</p>')}
  ${tasks.slice(0,3).map((x,i)=>card(['Basic example','Intermediate example','Data Engineering example'][i],'<p>'+esc(x.prompt)+'</p>'+code('data = '+x.cases[0].input+'\n'+x.solution)+'<h4>Walkthrough</h4><p>'+esc(x.guide)+'</p><h4>Expected output</h4>'+code(x.cases[0].out)+small(x.cost)+menuLinks([['practice/'+x.id+'/example','Run example'],['practice/'+x.id,'Practise from scratch']]))).join('')}
  ${card('Mistakes to avoid','<p>'+esc(l.mistake)+'</p><h4>Best practice</h4>'+esc(l.tip)+taskRow(tasks[3]))}
  ${card('Interview and assessment','<p>'+esc(question(id+'-q1').text)+'</p>'+linksFor(l))}
  ${card('Summary and revision',esc(l.concept.split('. ')[0])+'.'+small(l.tip)+(l.phase>=7&&l.phase<=12?nativeLink:''))}
  ${noteEditor(id)}
  <div class="actions">${button('Mark complete','complete',id,'primary')}${button('Skip lesson','skip',id)}${button('Reset lesson','resetLesson',id)}${next?link('lessons/'+next.id,'Next lesson →','button'):link('projects','Capstone →','button')}</div></article>`;
}
Object.assign(actions,{
  complete:k=>{P.lessons[k]='done';P.reviews[k]={start:iso(),step:0};log('lesson',k,k,'done');refresh();notice('Lesson complete. First review in one day.')},
  skip:k=>{P.lessons[k]='skip';delete P.reviews[k];log('lesson',k,k,'skip');location.hash='lessons/'+statistics().next.id},
  resetLesson:async k=>{if(confirm('Reset this lesson, including attempts, drafts and review history? Notes and bookmarks stay.')){await resetTopic(k);refresh()}},
  saveNote:k=>{P.notes[k]=$('note').value;notice('Note saved');return save()},
  deleteNote:k=>{if(confirm('Delete this note?')){delete P.notes[k];save();refresh()}},
});
function practicePage(){
  const x=task(id);
  if(x)return editor(x,mode==='example');
  const kind=['debug','challenge','guided'].includes(id)?id:'guided';
  const filtered=exercises.filter(t=>(kind==='debug')===(t.type==='Debug')&&(!mode||t.level===mode));
  return menuLinks([['practice/guided','Guided practice'],['practice/challenge','Challenge'],['practice/debug','Debugging'],['assessments/predict','Predict the output']],'practice/'+kind)+
    menuLinks(['All','Beginner','Easy','Medium','Hard','Advanced'].map(d=>['practice/'+kind+(d==='All'?'':'/'+d),d]),'practice/'+kind+(mode?'/'+mode:''))+
    small(filtered.length+' problems · '+(kind==='challenge'?'Try independently without hints.':'Open a problem to start.'))+
    phases.map((p,i)=>{
      const a=filtered.filter(t=>lesson(t.lesson).phase===i+1);
      return a.length?card(p,a.map(t=>row('practice/'+t.id+'/'+kind,t.prompt,t.level+' · '+lesson(t.lesson).title,S.solved.has(t.id)?'✓':'→')).join('')):'';
    }).join('');
}
function lab(){
  return card('Local CPython workspace',small('Extract the lab archive and follow its README. Use these scripts for operating system processes, profiling and concurrency. They run independently of this page.')+nativeLink)+
    card('Build a pipeline',row('projects','Ten project kits','Download data, mappings, validators and reference implementations'))+
    phases.map((p,i)=>card(p,exercises.filter(x=>x.type==='Data Engineering'&&lesson(x.lesson).phase===i+1).map(taskRow).join(''))).join('');
}
function projectPage(){
  const p=projects.find(o=>o.id===id);
  if(!p)return '<div class="grid">'+projects.map(o=>card(tag(o.id)+' '+esc(o.title),small(o.brief)+link('projects/'+o.id,esc(P.projects[o.id]||'Start project')+' →','more'))).join('')+'</div>';
  return '<article class="reading">'+link('projects','← Project library')+'<h2>'+esc(p.title)+'</h2>'+small(p.brief)+
    card('Assignment','<ol>'+p.steps.map(s=>'<li>'+esc(s)+'</li>').join('')+'</ol><a class="button primary" download href="kits/'+p.id+'.zip">↓ Download project kit</a>')+
    card('Mapping',esc(p.mapping))+card('Validation rules',esc(p.rules))+
    card('Local workflow',small('Extract the ZIP. Read README.md inside the project directory. Implement starter.py, run it, then run validate.py against the expected files. Use py on Windows. Open reference.py only when you want the solution.')+code('python3 starter.py\npython3 validate.py')+
    small('Progress is self-reported · '+(P.projects[id]||'New'))+'<div class="actions">'+button('In progress','project','started')+button('Validation passed','project','done','primary')+'</div>')+'</article>';
}
actions.project=value=>{P.projects[id]=value;log('project',id,'',value);refresh()};
function testList(predict){
  return menuLinks([['assessments','Multiple choice'],['assessments/predict','Predict output'],['assessments/scenarios','DE scenarios']],'assessments'+(id?'/'+id:''))+
    phases.map((p,i)=>card(p,byPhase(i+1).map(l=>{
      const key=l.id+(predict?'-p':id==='scenarios'?'-q1':'-q0');
      const latest=P.events.filter(e=>e.id===key).at(-1);
      return row('assessments/'+key,l.title,predict?'Predict stdout':id==='scenarios'?'Scenario':'Concept · scenario · diagnosis',latest?latest.result?'✓':'Retry':'→');
    }).join(''))).join('');
}
function assessments(){
  const q=question(id),pred=id?.endsWith('-p')&&lesson(id.slice(0,-2));
  if(!q&&!pred)return testList(id==='predict');
  topic=q?.lesson||pred.id;
  const l=lesson(topic),x=task(topic+'-0');
  let body=pred?'<p>Predict exactly what appears on standard output, excluding one final newline.</p>'+code('data = '+x.cases[0].input+'\n'+x.solution)+'<textarea id="guess" aria-label="Prediction" rows="4"></textarea>'+button('Check prediction','answer','','primary'):
    '<p>'+esc(q.text)+'</p>'+(q.source?code(q.source):'')+q.choices.map((a,i)=>button(esc(a),'answer',i,'choice')).join('');
  return '<article class="reading">'+link('lessons/'+topic,esc(l.title))+card(pred?'Predict the output':q.kind,'<div id="question">'+body+'</div><div id="feedback" aria-live="polite"></div>')+'</article>';
}
actions.answer=(arg,b)=>{
  let q=question(id),x=task(topic+'-0');
  const actual=q?q.choices[+arg]:$('guess').value, expected=q?q.choices[q.answer]:x.cases[0].out;
  const ok=actual===expected;
  $('question').querySelectorAll('button,textarea').forEach(el=>el.disabled=true);
  b.classList.add(ok?'good':'bad');
  log(q?'quiz':'prediction',id,topic,ok,actual);
  const next=q?questions[questions.indexOf(q)+1]?.id:lessons[lessons.indexOf(lesson(topic))+1]?.id+'-p';
  $('feedback').innerHTML='<h4 class="'+(ok?'good':'bad')+'">'+(ok?'Correct':'Review this answer')+'</h4>'+code(expected)+small(q?q.why:x.guide)+
    menuLinks([['lessons/'+topic,'Review lesson'],['assessments'+(next&&!next.startsWith('undefined')?'/'+next:''),'Next →']]);
};
let clockId;
function startClock(seconds,end){
  const deadline=Date.now()+seconds*1000;
  const update=()=>{
    const left=Math.max(0,Math.ceil((deadline-Date.now())/1000));
    $('clock').textContent=Math.floor(left/60)+':'+String(left%60).padStart(2,'0')+' left';
    if(!left){clearInterval(clockId);end()}
  };
  clockId=setInterval(update,250);setTimeout(()=>{if($('clock'))update()},0);
}
function interview(){
  const l=lesson(id);
  if(!l)return small('Explain a decision in 90 seconds, then compare with the rubric. The coding round has a ten-minute limit.')+
    phases.map((p,i)=>card(p,byPhase(i+1).map(o=>row('interview/'+o.id,o.title,question(o.id+'-q1').text)).join(''))).join('');
  topic=id;
  startClock(90,()=>actions.compare());
  return card(esc(l.title),'<b id="clock"></b><p>'+esc(question(id+'-q1').text)+'</p><textarea id="response" rows="6" aria-label="Interview answer"></textarea>'+button('Compare answer','compare','','primary')+'<div id="rubric"></div>')+link('practice/'+id+'-2/timed','Start timed coding round →','button');
}
actions.compare=()=>{
  clearInterval(clockId);$('response').disabled=true;
  $('rubric').innerHTML=small(question(id+'-q1').why)+small('Did you cover the key point and explain the trade-off?')+button('Yes','score','yes')+button('Needs practice','score','no');
};
actions.score=k=>{log('interview',id+'-i',id,k==='yes',$('response').value);location.hash='interview'};
const intervals=[1,3,7,14,30];
function revision(){
  const due=Object.entries(P.reviews).filter(([k,r])=>lesson(k)&&r.step<5).map(([k,r])=>({k,date:plus(intervals[r.step],r.start)})).sort((a,b)=>a.date.localeCompare(b.date));
  return card('Review queue',small('Review on days 1, 3, 7, 14 and 30 after completion. Recall the rule, solve a problem and then record your review.')+
    list(due,r=>row('lessons/'+r.k,lesson(r.k).title,r.date,r.date<=iso()?'Due':'Upcoming')+(r.date<=iso()?button('Record review','review',r.k):''),'Complete a lesson to schedule reviews.'))+
    card('Completed topics',list(lessons.filter(l=>P.lessons[l.id]==='done'),lessonRow))+card('Mistakes',link('mistakes',S.wrong.size+' open items →'));
}
actions.review=k=>{P.reviews[k].step++;log('review',k,k,true);refresh()};
function mistakes(){
  const fails=P.events.filter(e=>['submit','prediction','quiz','interview'].includes(e.kind)&&e.result===false);
  return card('Try again',list([...S.wrong.values()],e=>row(({submit:'practice/',prediction:'assessments/',quiz:'assessments/',interview:'interview/'})[e.kind]+(e.kind==='interview'?e.lesson:e.id),lesson(e.lesson)?.title,e.kind+' · '+fails.filter(a=>a.id===e.id).length+' failed attempts'),'You have no unresolved attempts.'))+
    card('Incorrect answers and submissions',list(fails.reverse(),e=>'<details><summary>'+esc(e.day+' · '+e.kind+' · '+lesson(e.lesson)?.title)+'</summary>'+code(e.detail)+link('lessons/'+e.lesson,'Review topic')+'</details>'));
}
function sheet(n){
  return '# '+phaseName(n)+'\n\n'+byPhase(n).map(l=>'## '+l.title+'\n\n'+l.syntax+'\n\n'+
    '~~~python\ndata = '+task(l.id+'-0').cases[0].input+'\n'+task(l.id+'-0').solution+'\n~~~\n\n'+l.tip).join('\n\n');
}
function sheets(){
  return card('Quick references',phases.map((p,i)=>row('sheets/'+(i+1),p)).join(''))+(byPhase(Number(id)).length?button('Download Markdown','sheet',id,'primary')+code(sheet(+id)):'');
}
actions.sheet=k=>download('phase-'+k+'.md',sheet(+k));
function notes(){
  return button('Export as Markdown','exportNotes')+noteEditor('general')+
    card('Lesson notes',list(Object.keys(P.notes).filter(k=>lesson(k)),k=>row('lessons/'+k,lesson(k).title,P.notes[k])))+
    card('Snippets',list(Object.keys(P.snippets),k=>'<textarea aria-label="Saved snippet" rows="5" id="'+k+'">'+esc(P.snippets[k])+'</textarea>'+button('Update','updateSnippet',k)+button('Delete','removeSnippet',k)));
}
actions.updateSnippet=k=>{P.snippets[k]=$(k).value;notice('Snippet updated');return save()};
actions.removeSnippet=k=>{if(confirm('Delete saved code?')){delete P.snippets[k];save();refresh()}};
actions.exportNotes=()=>download('python-learning-notes.md',Object.entries(P.notes).map(([k,n])=>'## '+(lesson(k)?.title||'General')+'\n\n'+n).join('\n\n')+'\n'+Object.values(P.snippets).map(s=>'~~~python\n'+s+'\n~~~').join('\n'));
function bookmarks(){
  return card('Lessons',list(lessons.filter(l=>P.marks[l.id]),lessonRow))+card('Exercises',list(exercises.filter(x=>P.marks[x.id]),taskRow));
}
function searchPage(){
  const has=s=>s.toLowerCase().includes(query.trim().toLowerCase());
  return card('Lessons',list(lessons.filter(l=>has([l.title,l.concept,l.syntax,l.tip].join(' '))),lessonRow))+card('Notes',list(Object.keys(P.notes).filter(k=>has(P.notes[k])),k=>row(lesson(k)?'lessons/'+k:'notes',lesson(k)?.title||'General',P.notes[k])))+card('Exercises',list(exercises.filter(x=>has(x.prompt)),taskRow));
}
function analytics(){
  return metrics()+charts()+card('Phase breakdown',phases.map((p,i)=>row('lessons/'+(i+1),p,'Lessons completed',tally(i+1)+' / '+byPhase(i+1).length)).join(''))+
    card('Practice history',small(S.independent.size+' independently solved · '+(S.solved.size-S.independent.size)+' with hints or solutions · '+S.correct+' of '+S.total+' assessment answers correct')+
      list([...S.solved].filter(k=>task(k)),k=>taskRow(task(k))+button('Download passing code','passed',k)))+activity();
}
actions.passed=k=>download(k+'.py','data = '+task(k).cases[0].input+'\n'+P.events.filter(e=>e.kind==='submit'&&e.id===k&&e.result).at(-1).detail);
function settings(){
  return card('Daily plan',small('Choose a target in minutes. Active time is counted in focused 15-second intervals, pausing after two idle minutes.')+
    '<div class="actions">'+[30,60,90,120].map(n=>button(n+' min','target',n,P.target===n?'primary':'')).join('')+'</div>'+
    small('Suggested split · '+P.target/2+' min learning, '+P.target/3+' min coding, '+P.target/6+' min revision.')+button(P.light?'Dark theme':'Light theme','theme'))+
    card('Local data',small('Your progress lives in this browser at this address. Use one tab. Export before clearing site data or moving between GitHub Pages and localhost. Restore replaces the full profile. Only import backups you trust.')+
      button('Export JSON backup','backup','','primary')+'<label>Restore JSON<input type="file" accept=".json" id="backup"></label>'+button('Restore backup','restore'))+
    card('Reset workspace',small('Individual lessons have a separate reset button.')+button('Reset all progress','wipe','','bad'));
}
actions.theme=()=>{P.light=!P.light;save();refresh()};
actions.target=n=>{P.target=Number(n);save();refresh()};
actions.backup=()=>download('python-learning-'+iso()+'.json',JSON.stringify(P,null,2));
actions.restore=async()=>{
  const file=$('backup').files[0];if(!file)return notice('Choose a backup first.');
  const profile=validateProfile(JSON.parse(await file.text()));
  if(confirm('Replace all current data with the selected backup?')){await replaceProfile(profile);refresh();notice('Backup restored')}
};
actions.wipe=async()=>{if(prompt('Type RESET to erase all progress, notes, drafts and settings.')==='RESET'){await replaceProfile(fresh());location.hash='home';refresh()}};
