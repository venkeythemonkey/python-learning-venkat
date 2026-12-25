"""Check the published bank independently of authoring. Run trusted checked-in examples only."""
from pathlib import Path
import ast
import difflib
import json
import re
from zipfile import ZipFile
from build import ROOT,CONTENT,compile_course,check,execute

def load_course():
    course={}
    for line in (ROOT/'site/course.js').read_text(encoding='utf8').splitlines():
        key,payload=line.removeprefix('const ').split(' = ',1)
        course[key]=json.loads(payload.removesuffix(';'))
    return course

def validate(course):
    lessons=course['lessons'];exercises=course['exercises'];questions=course['questions']
    ids=[l['id'] for l in lessons]
    check(len(ids)==len(set(ids))>=100,'missing or repeated lessons')
    check({l['phase'] for l in lessons}==set(range(1,14)),'missing phases')
    for i,l in enumerate(lessons):
        check(l['prev']==(ids[i-1] if i else ''),'broken prerequisite '+l['id'])
        check(all(l.get(k) for k in ('title','concept','syntax','mistake','tip','minutes')),'incomplete lesson')
        links=[x['id'] for x in exercises if x['lesson']==l['id']]+[q['id'] for q in questions if q['lesson']==l['id']]
        check(links==[l['id']+'-'+k for k in ['0','1','2','d','q0','q1','q2']],l['id']+' missing links')
    check(len(questions)>=300 and len({q['id'] for q in questions})==len(questions),'questions')
    for q in questions:
        check(q['lesson'] in ids and len(set(q['choices']))==3 and all(q['choices']) and q['why'] and
              q['text'] and q['answer'] in range(3),q['id']+' invalid answer')
    check(len({x['id'] for x in exercises})==len(exercises),'duplicate exercises')
    n=alt=bugs=0
    prompts={}
    for x in exercises:
        key=x['id']
        check(x['lesson'] in ids and x['guide'] and x['prompt'] and x['solution'],key)
        cases=x['cases']
        check(len({c['input'] for c in cases})>=3,key+' insufficient cases')
        buggy=False
        for c in cases:
            sample=c['input'];expected=c['out']
            check(isinstance(expected,str) and sample, key+' invalid case')
            ast.literal_eval(sample)
            check(execute(x['solution'],sample)==expected,key+' wrong output '+sample)
            n+=1
            if x['alt']:
                check(execute(x['alt'],sample)==expected,key+' alternative '+sample)
                alt+=1
            if x['type']=='Debug':
                try:result=execute(x['starter'],sample)
                except Exception:buggy=True
                else:buggy |= result!=expected
        if x['type']=='Debug':
            check(buggy,key+' bug has no failing test')
            bugs+=1
        else:
            normal=' '.join(re.findall(r'[a-z]+',x['prompt'].lower()))
            for other,k in prompts.items():
                if min(len(normal),len(other))<.8*max(len(normal),len(other)):continue
                m=difflib.SequenceMatcher(None,normal,other)
                if m.quick_ratio()>.92 and m.ratio()>.92:
                    raise ValueError('near duplicate: '+key+' '+k)
            prompts[normal]=key
    check(len(prompts)>=300 and bugs>=75,'short bank')
    print(len(ids),'lessons,',len(prompts),'coding prompts,',bugs,'debugging,',len(questions),'MCQs')
    print(n,'reference runs and',alt,'alternative runs passed')
    check(course==compile_course(),'Published files differ from source. Run tools/build.py and review the diff.')
    for folder,key in [('assessments','questions'),('solutions','solution'),('cases','cases'),('exercises','exercises')]:
        bank=json.loads((CONTENT/folder/'bank.json').read_text(encoding='utf8'))
        expected=questions if folder=='assessments' else [{k:v for k,v in x.items() if k not in ('cases','solution')} for x in exercises] if folder=='exercises' else {x['id']:x[key] for x in exercises}
        check(bank==expected,'outdated '+folder)
    for key in range(1,11):
        folder=ROOT/'projects'/f'{key:02}'
        for name in ['README.md','MAPPING.md','reference.py','validate.py','starter.py']:
            check((folder/name).is_file(),str(folder/name))
        for group in ['input','expected']:
            check(any((folder/group).glob('*')),str(folder/group))
        with ZipFile(ROOT/'site/kits'/f'{key:02}.zip') as archive:
            check(archive.testzip() is None,'broken download')
    site=ROOT/'site'
    for url in re.findall(r'(?:src|href)="([^"]+)"',(site/'index.html').read_text(encoding='utf8')):
        check(not url.startswith(('/','http:','https:')) and (url.startswith('vendor/') or (site/url).is_file()),url)
    with ZipFile(site/'native-lab.zip') as archive:
        check(archive.testzip() is None,'native lab')
    print('Published banks, links and kit structure passed.')

if __name__=='__main__':validate(load_course())
