"""Regenerate checked-in game scripts. The game needs no Python runtime."""
import sys
sys.dont_write_bytecode=True
import agendas, culture, elections, politics
from core import write, finish, loc

def main():
    loc.clear()
    roots=agendas.build()
    elections_extra=elections.build(roots)
    cultural,pulse=culture.build()
    content=elections_extra+agendas.agenda_events()+cultural+politics.build(roots,pulse)
    write('events/USA_civic.txt','add_namespace = uslife\n\n'+content.rstrip()+'\n')
    finish()
    print(len(roots),'term routes,',content.count('id = uslife.')-content.count('{ id = uslife.'),'events,',len(loc),'English keys')

if __name__=='__main__':
    main()
