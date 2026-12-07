import sys, re, html, json, xml.etree.ElementTree as ET
root = ET.parse(sys.argv[1]).getroot()
out = {}
for dg in root.iter('diagram'):
    cells = {}; edges = []
    for c in dg.iter('mxCell'):
        a = c.attrib; g = c.find('mxGeometry')
        if a.get('edge') == '1':
            edges.append((a.get('source'), a.get('target'), a.get('style', '')))
        elif a.get('vertex') == '1':
            v = re.sub(r'<[^>]+>', ' ', html.unescape(a.get('value', ''))); v = re.sub(r'\s+', ' ', html.unescape(v)).strip()
            st = a.get('style', '')
            fc = re.search(r'fillColor=([^;]+)', st)
            cells[a['id']] = dict(v=v, x=float(g.get('x', 0)) if g is not None else 0, y=float(g.get('y', 0)) if g is not None else 0,
                                  w=float(g.get('width', 0)) if g is not None else 0, fill=fc.group(1) if fc else '', st=st[:60])
    out[dg.get('name')] = dict(cells=cells, edges=edges)
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False)
for k, d in out.items():
    print(k, len(d['cells']), 'vertices', len(d['edges']), 'edges')
