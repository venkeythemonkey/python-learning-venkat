"""Compile trusted author content only. Does not read user data or submissions."""
import ast
import contextlib
import difflib
import io
import json
import os
from pathlib import Path
import random
import re
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
CONTENT=ROOT/'content'
PHASES=['Python Fundamentals','Control Flow','Strings and Text Processing','Python Data Structures','Functions','File Handling and Data Processing','Exception Handling and Debugging','Object-Oriented Programming','Advanced Python','Python Standard Library for Data Engineering','Performance and Optimisation','Production-Quality Python','Data Engineering Patterns']
LEVELS=['Beginner','Easy','Medium','Hard','Advanced']

def unescape(text):
    return text.replace(r'\\n','\x00').replace(r'\n','\n').replace('\x00',r'\n')

def execute(source, sample):
    data=ast.literal_eval(sample)
    old=sys.stdin
    out=io.StringIO()
    with tempfile.TemporaryDirectory() as temp, contextlib.chdir(temp),contextlib.redirect_stdout(out):
        Path('input.txt').write_text(str(data),encoding='utf-8')
        sys.stdin=io.StringIO(str(data)+'\n')
        try:
            exec(compile(source,'example.py','exec'),{'data':data,'__name__':'__main__'})
        finally:
            sys.stdin=old
    return out.getvalue().removesuffix('\n')

def check(cond,msg):
    if not cond:raise ValueError(msg)

def fields(line,n):
    a=[x.strip() for x in line.split('~')]
    check(len(a)>=n and all(a),line)
    return a

def compile_course():
    lessons=[];exercises=[];questions=[]
    for file in sorted((CONTENT/'lessons').glob('*.txt')):
        phase=int(file.stem)
        for i,block in enumerate(re.split(r'\n\s*\n',file.read_text(encoding='utf8').strip()),1):
            lines=block.splitlines()
            lid=f'l{phase:02}{i:02}'
            check(len(lines)==7,(lid,len(lines)))
            title,concept,syntax,mistake,tip=fields(lines[0],5)
            l=dict(id=lid,phase=phase,title=title,concept=concept,syntax=syntax,mistake=mistake,tip=tip,
                   minutes=15+5*((phase-1)//3),prev=lessons[-1]['id'] if lessons else '')
            lessons.append(l)
            interview,*answers=fields(lines[1],4)
            q,a,b,c,why=fields(lines[2],5)
            bug,fix,w1,w2=fields(lines[6],4)
            for j,line in enumerate(lines[3:6]):
                prompt,values,source,guide,*options=fields(line,4)
                source=unescape(source)
                cases=[]
                for sample in values.split(';'):
                    try:out=execute(source,sample)
                    except Exception:
                        print('Error in',lid,prompt,repr(sample));raise
                    cases.append(dict(input=sample,out=out))
                check(len(set(c['input'] for c in cases))>=3,(lid,prompt))
                level=LEVELS[min(4,(phase-1)//3+(j==2))]
                x=dict(id=lid+'-'+str(j),lesson=lid,level=level,prompt=prompt,cases=cases,solution=source,guide=guide,
                       starter='# data is already set. Write your code here.\n',cost=options[0] if options else '',
                       alt=unescape(options[1]) if len(options)>1 else '',type=['Basic','Intermediate','Data Engineering'][j])
                exercises.append(x)
            base,mid,de=exercises[-3:]
            exercises.append(dict(mid,id=lid+'-d',type='Debug',starter=unescape(bug),prompt='Repair the program. '+mid['prompt'],guide=fix+'. '+mid['guide']))
            for j,(text,choices,reason) in enumerate([
                (q,[a,b,c],why),(interview,answers,answers[0]+' '+tip),
                ('Diagnose this attempt. '+mid['prompt'],[fix,w1,w2],mid['guide'])]):
                correct=choices[0]
                random.Random(lid+str(j)).shuffle(choices)
                questions.append(dict(id=lid+'-q'+str(j),lesson=lid,text=text,choices=choices,answer=choices.index(correct),
                   why=reason,source=('data = '+mid['cases'][0]['input']+'\n'+unescape(bug)) if j==2 else '',kind=['Concept','Scenario','Diagnosis'][j]))
    return dict(phases=PHASES,lessons=lessons,exercises=exercises,questions=questions)

def dump(c):
    for name,key in [('exercises','exercises'),('assessments','questions'),('solutions',None),('cases',None)]:
        folder=CONTENT/name;folder.mkdir(exist_ok=True)
        data=c[key] if key else {x['id']:x['cases' if name=='cases' else 'solution'] for x in c['exercises']}
        if name=='exercises':data=[{k:v for k,v in x.items() if k not in ['solution','cases']} for x in data]
        (folder/'bank.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    (ROOT/'site/course.js').write_text(''.join('const '+k+' = '+json.dumps(v,ensure_ascii=False)+';\n' for k,v in c.items()),encoding='utf8')
    lines=['# Curriculum','']
    for n,p in enumerate(PHASES,1):
        lines+=['## '+str(n)+' · '+p,'']+['- '+l['id']+' '+l['title'] for l in c['lessons'] if l['phase']==n]+['']
    (ROOT/'CURRICULUM.md').write_text('\n'.join(lines),encoding='utf8')
    n=len(c['lessons'])
    (ROOT/'CONTENT_INVENTORY.md').write_text(f'''# Compiled inventory
- {n} lessons across {len(set(l['phase'] for l in c['lessons']))} phases
- {3*n} original coding prompts plus {n} debugging variants
- {len(c['questions'])} multiple-choice items (concept, scenario, diagnosis)
- {n} free-response predictions from runnable examples
- {n} interview prompts reuse scenario questions
- {sum(len(x['cases']) for x in c['exercises'])} checks including debug variants
''',encoding='utf8')
if __name__=='__main__':
    course=compile_course()
    dump(course)
    print(len(course['lessons']),'lessons built')
