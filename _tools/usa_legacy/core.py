"""Authoring helpers for CWIC. Run build.py from anywhere after editing the source tables."""
import re
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parents[1] / "Cold War Iron Curtain"
loc = {}
def read(path):
    return (MOD / path).read_text(encoding="utf-8-sig")
def write(path, text):
    file = MOD / path
    bom = str(path).endswith(".yml") or (file.exists() and file.read_bytes().startswith(b'\xef\xbb\xbf'))
    text = text.replace('\r\n','\n')
    if file.name.startswith('USA_civic'):
        text='\n'.join(line.rstrip() for line in text.splitlines()).rstrip()+'\n'
    if not file.exists() or read(path) != text:
        file.write_text(text, encoding="utf-8-sig" if bom else "utf-8", newline='\n')
def label(k,v):
    assert k not in loc or loc[k]==v, (k,v)
    assert '"' not in v and '\n' not in v, (k,v)
    loc[k]=v
    return k
def finish():
    write("localisation/english/USA_civic_l_english.yml","l_english:\n"+''.join(f' {k}:0 "{v}"\n' for k,v in loc.items()))
def bodyend(s,start):
    i=s.index('{',start)
    depth=0
    for m in re.finditer(r'"(?:\\.|[^"\\])*"|#[^\n]*|[{}]',s[i:]):
        t=m.group()
        if t=='{': depth+=1
        if t=='}':
            depth-=1
            if not depth: return i+m.end()
    raise ValueError(s[start:start+60])
def blocks(s,key):
    it=re.finditer(r'(?m)^[ \t]*'+key+r'\s*=\s*\{',s)
    return [s[m.start():bodyend(s,m.start())] for m in it]
def indent(text,n=1):
    return '\n'.join(('\t'*n+x if x.strip() else '') for x in text.splitlines())
def flag(f):
    return "has_country_flag = usl_"+f
def mark(f):
    return "set_country_flag = usl_"+f
def clear(f):
    return "clr_country_flag = usl_"+f
def unless(cond):
    return 'NOT = { '+cond+' }'
def when(cond,yes,no=''):
    return 'if = { limit = { '+cond+' } '+yes+' }'+(' else = { '+no+' }' if no else '')
def choice(text,action,weight=1,condition=''):
    return text, action, weight, condition
def event(num,title,desc,choices,pic='GFX_report_event_usa_election_generic',trigger='',immediate='',namespace='uslife'):
    event_id=f'{namespace}.{num}'
    s=f'country_event = {{\n\tid = {event_id}\n\ttitle = {label(event_id+".t",title)}\n'
    if isinstance(desc,str):
        s+='\tdesc = '+label(event_id+'.body',desc)+'\n'
    else:
        for i,(test,d) in enumerate(desc):
            key=label(f'{event_id}.d{i}',d)
            s+='\tdesc = '+('{'+' trigger = { '+test+' } text = '+key+' }' if test else key)+'\n'
    s+=f'\tpicture = {pic}\n\tis_triggered_only = yes\n'
    if trigger: s+='\ttrigger = { '+trigger+' }\n'
    if immediate: s+='\timmediate = { '+immediate+' }\n'
    for i,(t,a,w,c) in enumerate(choices):
        key=label(f'{event_id}.option_{i+1}',t)
        s+='\toption = {\n\t\tname = '+key+'\n'
        if c: s+='\t\ttrigger = { '+c+' }\n'
        if w is not None: s+='\t\tai_chance = { factor = '+str(w)+' }\n'
        s+=indent(a,2)+'\n\t}\n'
    if namespace=='usa':
        s=s.replace('title = usa.', 'title = usl_ballot.').replace('desc = usa.', 'desc = usl_ballot.').replace('name = usa.', 'name = usl_ballot.')
        for key in list(loc):
            if key.startswith(event_id+'.'):
                loc[key.replace('usa.', 'usl_ballot.')]=loc.pop(key)
    return s+'}\n\n'
def fire(i):
    return f'country_event = {{ id = uslife.{i} days = 1 }}'
def effect(name,contents):
    return name+' = {\n'+indent(contents)+'\n}\n\n'
def numvar(name,val):
    return f'set_variable = {{ usl_{name} = {val} }}'
def value(name,val):
    return f'check_variable = {{ usl_{name} = {val} }}'
def inc(name,val=1):
    return f'add_to_variable = {{ usl_{name} = {val} }}'
