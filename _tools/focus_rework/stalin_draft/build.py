"""Build stalin_tree_draft.html from template.html, data.json (run sched.py first) and tables.js."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
r = lambda n: open(os.path.join(HERE, n), encoding='utf-8').read()
html = r('template.html').replace('__DATA__', r('data.json').replace('</', '<\\/')).replace('__TABLES__', r('tables.js'))
open(os.path.join(HERE, 'stalin_tree_draft.html'), 'w', encoding='utf-8').write(html)
print('wrote stalin_tree_draft.html')
