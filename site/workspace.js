'use strict';
let worker,limit,cm,workspace,saveTimer;
window.addEventListener('pagehide',()=>{if(workspace)save()});
const source=()=>cm?cm.getValue():$('source').value;
function changeSource(text){
  if(cm)cm.setValue(text);else $('source').value=text;
  draft();
}
function draft(){
  P.drafts[workspace.key]=source();
  clearTimeout(saveTimer);saveTimer=setTimeout(()=>save(),400);
}
function stopWorker(){
  clearTimeout(limit);
  if(worker)worker.terminate();
  worker=null;
  if($('run')){$('run').disabled=false;$('stop').disabled=true;if($('submit'))$('submit').disabled=false}
}
function closeEditor(){
  if(saveTimer){clearTimeout(saveTimer);saveTimer=null;save()}
  if(cm)cm.toTextArea();cm=null;workspace=null;stopWorker();
}
function mark(k){return button(P.marks[k]?'★ Saved':'☆ Bookmark','mark',k)}
actions.mark=(k,b)=>{
  if(P.marks[k])delete P.marks[k];else P.marks[k]='yes';
  b.textContent=P.marks[k]?'★ Saved':'☆ Bookmark';return save();
};
function editor(x,example=false){
  topic=x?.lesson||'';
  const key=x?x.id+(example?'-example':''):'playground';
  const first=x?.cases[0]||{input:"'orders'",out:'orders'};
  const initial=example?x.solution:x?.starter??'print(data)';
  workspace={x,key,initial,example,hints:0};
  const attempts=P.events.filter(e=>e.id===key&&['run','submit'].includes(e.kind)).reverse();
  const guided=x&&!example&&!['challenge','timed'].includes(mode);
  return `<div class="split">
  <section class="panel problem">
  ${x?tag(x.level)+' '+tag(example?'Worked example':mode||x.type)+link('lessons/'+topic,'← Lesson','more'):tag('Free practice')}
  <h2>${esc(x?lesson(topic).title:'Python sandbox')}</h2>
  <p>${esc(x?.prompt||'Try a program. A fresh working directory is created for each run. The local input.txt file starts with the text representation of data.')}</p>
  ${mode==='timed'?'<b id="clock"></b>':''}
  ${x?mark(x.id):''}
  <h4>Sample input</h4>${code('data = '+first.input)}
  <p>Use the supplied name <b>data</b>. The box accepts a Python literal, including quotes for text. Keep the same type as the sample. The virtual file <b>input.txt</b> and standard input also receive this value as text.</p>
  <label>Custom data<textarea id="sample" rows="2">${esc(first.input)}</textarea></label>
  <details><summary>Override stdin or input.txt</summary>
  <label><input type="checkbox" id="override"> Use these fields on Run</label>
  <label>Standard input<textarea id="stdin" rows="3"></textarea></label>
  <label>Virtual input.txt<textarea id="virtual" rows="4"></textarea></label></details>
  ${x?'<h4>Expected output · sample</h4>'+code(first.out)+small('Print only the requested result. Checks preserve spacing and ignore one final newline. Each submission has 8 seconds for all cases.') :''}
  ${example?small(x.guide):guided?'<div class="actions">'+button('Next hint','hint')+button('Reveal solution','solution')+'</div><div id="advice"></div>':x?small('Independent attempt. Hints and solutions are disabled in this mode.'):''}
  </section>
  <section id="work" class="panel">
  <div class="actions"><b>main.py</b>${button('Reset','resetCode')}${button('Copy','copy')}${button('↓ .py','download')}${button('Full screen','expand')}</div>
  <textarea id="source" spellcheck="false" rows="16" aria-label="Python code">${esc(P.drafts[key]??initial)}</textarea>
  <div class="actions"><button class="primary" data-action="run" id="run">▷ Run code</button>
  <button id="stop" disabled data-action="stop">Stop</button>
  ${x&&!example?'<button id="submit" data-action="submit">Check tests</button>':''}
  ${button('Clear output','clear')}${button('Save snippet','snippet')}</div>
  <small>Ctrl + Enter runs · Ctrl + Shift + Enter checks · Esc leaves full screen</small>
  <h4>Console · actual output</h4><div aria-live="polite" id="console">${small('Ready for a run.')}</div>
  <label>Previous attempts<select id="history"><option value="">Restore code…</option>${attempts.map((a,i)=>`<option value="${i}">${new Date(a.time).toLocaleString()} · ${a.kind} · ${a.result?'OK':'Retry'}</option>`).join('')}</select></label>
  </section></div>`;
}
function mountEditor(){
  if(window.CodeMirror){
    cm=CodeMirror.fromTextArea($('source'),{mode:'python',lineNumbers:true,indentUnit:4,indentWithTabs:false,tabSize:4,extraKeys:{Tab:c=>c.somethingSelected()?c.indentSelection('add'):c.replaceSelection('    ')}});
    cm.on('change',draft);
  }else{$('source').oninput=draft;notice('Run tools/install.py to install CodeMirror and Pyodide.')}
  $('history').onchange=e=>{
    if(e.target.value!=='')changeSource(P.events.filter(a=>a.id===workspace.key&&['run','submit'].includes(a.kind)).reverse()[Number(e.target.value)].detail);
  };
  if(mode==='timed')startClock(600,()=>{actions.stop();$('run').disabled=$('submit').disabled=true;log('interview',workspace.key,topic,false,'Time expired')});
}
function execute(check){
  if(worker||$('run').disabled||check&&!$('submit'))return;
  if(location.protocol==='file:'){notice('Use start.sh or start.bat and open http://127.0.0.1:5050/');return}
  const {key,x}=workspace, text=source(),cases=check?x.cases:[{input:$('sample').value}];
  const custom=!check&&$('override').checked;
  const finish=(success,html)=>{
    $('console').innerHTML=html;
    stopWorker();
    log(check?'submit':'run',key,topic,success,text);
    if(mode==='timed'&&check&&success){clearInterval(clockId);$('clock').textContent='Solved in time'}
    const option=new Option(new Date().toLocaleTimeString()+' · '+(success?'OK':'Retry'),'0');
    const select=$('history');
    Array.from(select.options).slice(1).forEach(o=>o.value=String(Number(o.value)+1));
    select.add(option,1);
  };
  const fail=msg=>finish(false,'<pre class="bad">'+esc(msg)+'</pre>');
  worker=new Worker('worker.js');
  $('run').disabled=true;$('stop').disabled=false;if($('submit'))$('submit').disabled=true;
  $('console').textContent='Starting local Python…';
  limit=setTimeout(()=>fail('Runtime did not start. Check local assets.'),45000);
  worker.onerror=e=>fail(e.message+' · Run tools/install.py first.');
  worker.onmessage=({data})=>{
    if(data.started){
      clearTimeout(limit);limit=setTimeout(()=>fail('Time limit reached. Worker stopped.'),8000);
      $('console').textContent='Running…';return;
    }
    if(data.error){fail(data.error+' · Check local installation.');return}
    let passed=0;
    const output=data.results.map((r,i)=>{
      const ok=!r.failed&&(!check||r.out===cases[i].out);
      if(ok)passed++;
      return `<div class="${ok?'good':'bad'}">${check?'Case '+(i+1)+' · ':''}${ok?'Passed':r.failed?'Python error':'Output differs'}</div>`+
      (!ok&&check?'Input'+code(cases[i].input)+'Expected'+code(cases[i].out):'')+
      (r.err?'<pre class="bad">'+esc(r.err)+'</pre>':'')+'Actual'+code(r.out);
    }).join('');
    finish(passed===cases.length,`<p>${check?passed+' / '+cases.length+' passed · ':''}${data.ms} ms</p>`+output);
  };
  worker.postMessage({source:text,samples:cases.map(c=>c.input),stdin:custom?$('stdin').value:null,file:custom?$('virtual').value:null});
}
Object.assign(actions,{
  run:()=>execute(false),submit:()=>execute(true),
  stop:()=>{stopWorker();$('console').textContent='Execution stopped.'},
  resetCode:()=>{if(confirm('Restore starter code?'))changeSource(workspace.initial)},
  clear:()=>{$('console').textContent=''},
  copy:async()=>{await navigator.clipboard.writeText(source());notice('Code copied')},
  download:()=>download(workspace.key+'.py','data = '+$('sample').value+'\n'+source()),
  snippet:()=>{P.snippets['s'+Date.now()]=source();notice('Saved in My Notes');return save()},
  expand:()=>{$('work').classList.toggle('full');cm?.refresh()},
  hint:()=>{
    const {x}=workspace;
    if(!P.help[x.id])P.help[x.id]='hint';
    const hints=[lesson(x.lesson).syntax,x.guide,'Trace this next case: '+x.cases[1].input+' → '+x.cases[1].out];
    if(workspace.hints<hints.length)$('advice').innerHTML+=small(hints[workspace.hints++]);else notice('All hints shown');
    return save();
  },
  solution:()=>{
    const {x}=workspace;P.help[x.id]='solution';
    $('advice').innerHTML=code(x.solution)+small(x.guide)+small(x.cost)+(x.alt?'<h4>Alternative</h4>'+code(x.alt):'');return save();
  }
});
document.addEventListener('keydown',e=>{
  if(!workspace)return;
  if(e.key==='Escape'&&$('work').classList.contains('full'))actions.expand();
  if(e.key==='Enter'&&(e.ctrlKey||e.metaKey)){e.preventDefault();execute(e.shiftKey)}
});
