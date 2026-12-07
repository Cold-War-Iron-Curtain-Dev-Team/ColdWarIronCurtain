"""Build <draft>/<META['out']> from template.html, <draft>/data.json (run sched.py first) and <draft>/tables.js.

Usage: python build.py stalin
"""
import html, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
folder = os.path.join(HERE, sys.argv[1])
r = lambda *p: open(os.path.join(*p), encoding='utf-8').read()
data = r(folder, 'data.json')
meta = json.loads(data)['META']
page = r(HERE, 'template.html')
meta.setdefault('path_btn', 'Show historical path')
meta['nav'] = ''.join(f'<button class="nav" data-x="{x}">{html.escape(n)}</button>' for n, x in meta['nav'])
for k, v in meta.items():
    if isinstance(v, str):
        page = page.replace('{{' + k + '}}', v)  # our own prose; may hold <code>
page = page.replace('__DATA__', data.replace('</', '<\\/')).replace('__TABLES__', r(folder, 'tables.js'))
assert '{{' not in page, 'unfilled placeholder'
open(os.path.join(folder, meta['out']), 'w', encoding='utf-8').write(page)
print('wrote', meta['out'])
