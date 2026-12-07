"""Build a kit draft: tables.js from data.py's TABLES, then sched.py, shape.py and build.py. Usage (from drafts/): python kitbuild.py <draft>"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
d = sys.argv[1]
sys.path.insert(0, HERE)
import kit
ns = {}
exec(compile(open(os.path.join(HERE, d, 'data.py'), encoding='utf-8').read(), 'data.py', 'exec'), ns)
open(os.path.join(HERE, d, 'tables.js'), 'w', encoding='utf-8').write(kit.tables_js(**ns.get('TABLES', {})))
ok = True
for cmd in (['sched.py', d], ['shape.py', d], ['build.py', d]):
    r = subprocess.run([sys.executable, os.path.join(HERE, cmd[0])] + cmd[1:], cwd=HERE, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().split('\n')
    print('\n'.join(out[-14:] if cmd[0] != 'sched.py' or r.returncode else out[-1:]))
    ok &= r.returncode == 0
sys.exit(0 if ok else 1)
