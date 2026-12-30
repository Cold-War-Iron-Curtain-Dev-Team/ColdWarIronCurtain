"""Keep the Congress panel's screen positions aligned with the authored layout."""
import re
from core import blocks, bodyend, read, write


def build():
    # HOI4 ignores x on containerWindowType. Icons, text and hit targets need
    # absolute coordinates. Share one variable per column and move them together.
    gui='common/scripted_guis/US_CONGRESS.txt'
    effects='common/scripted_effects/USA_congress_gui_effects.txt'
    w=read('interface/WMD.gui')
    start=w.rfind('{',0,w.index('name = "US_CONGRESS_UI"'))
    panel=w[start+1:bodyend(w,start)-1]
    coords={}
    for m in re.finditer(r'(?im)^\s*(?:button|icon|instanttextbox)type\s*=\s*\{',panel):
        control=panel[m.start():bodyend(panel,m.start())]
        name=re.search(r'\bname\s*=\s*"?(\w+)',control)[1]
        assert name not in coords,name
        coords[name]=int(re.search(r'\bposition\s*=\s*\{\s*x\s*=\s*(\d+)',control)[1])

    text=read(gui)
    old,=blocks(blocks(text,'US_CONGRESS')[0],'properties')
    props=re.sub(r'(?m)^\s*# Generated Congress columns.*?[\s\S]*?^\s*# End Congress columns\n','\n',old)
    props=re.sub(r' x = usa_congress_x_\d+\?\d+','',props)
    rows=['            # Generated Congress columns (run _tools/usa_legacy/build.py after moving a widget).']
    for name,x in coords.items():
        # The fallback also preserves the dock on a paused pre-update save.
        field=f'x = usa_congress_x_{x}?{x}'
        key=re.compile(r'(?m)^([ \t]*'+re.escape(name)+r'\s*=\s*\{)')
        if key.search(props):
            props=key.sub(r'\1 '+field,props)
        else:
            rows.append('            '+name+' = { '+field+' }')
    rows.append('            # End Congress columns')
    end=props.rfind('}')
    props=props[:end].rstrip()+'\n'+'\n'.join(rows)+'\n        }'
    write(gui,text.replace(old,props))

    text=read(effects)
    old,=blocks(text,'USA_position_congress')
    rows=['USA_position_congress = {']
    for x in sorted(set(coords.values())):
        rows.append(f'    set_variable = {{ usa_congress_x_{x} = {x} }}')
        rows.append(f'    add_to_variable = {{ usa_congress_x_{x} = usa_congress_shift }}')
    write(effects,text.replace(old,'\n'.join(rows+['}'])))
