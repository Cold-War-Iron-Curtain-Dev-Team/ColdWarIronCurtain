"""Draw the screen of the American technology base to PNG, one picture per page.

    set HOI4_DIR=<folder that holds hoi4.exe>
    python -I -B _tools/gui_preview/render_silicon_valley.py <output folder> [date] [start]

The game state is not made up: the board's own script is run offline to the given date (default 1985.6.1) from
the given start (default the 1949 bookmark) by _tools/silicon_valley/script_sim.py, on the record's course. The
pictures are previews, not screenshots (see README.txt).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'silicon_valley'))
import guirender as G  # noqa: E402
import build_screen  # noqa: E402
from script_sim import Board  # noqa: E402


def state_at(date, start, answers=None):
    board = Board(start=start, ai=False, answers=answers).advance(date)
    flags = {flag for flag in board.flags if board.has_flag(board.flags, flag)}
    variables = dict(board.vars)
    variables['USA_sv_show'] = 1
    return G.State(tag='USA', date=board.date, flags=flags, vars=variables, arrays=dict(board.arrays))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    date = sys.argv[2] if len(sys.argv) > 2 else '1985.6.1'
    start = sys.argv[3] if len(sys.argv) > 3 else '1949.5.23'
    os.makedirs(out, exist_ok=True)
    data = G.Data()
    state = state_at(date, start)
    pages = [(index, key, {}) for index, (key, _label) in enumerate(build_screen.TABS)]
    names = [key for key, _label in build_screen.TABS]
    pages.append((names.index('people'), 'decisions', {'USA_sv_view_people': 1}))     # the pages that turn over
    pages.append((names.index('docket'), 'laws', {'USA_sv_view_docket': 1}))
    for index, key, view in pages:
        state.vars.update({'USA_sv_tab': index, 'USA_sv_view_people': 0, 'USA_sv_view_docket': 0, **view})
        renderer = G.Renderer(data, state, 'USA_Silicon_Valley_Board.gui', 'USA_Silicon_Valley_Board.txt')
        path = os.path.join(out, 'silicon_valley_%s_%s.png' % (key, date.replace('.', '-')))
        canvas = renderer.render(build_screen.WINDOW, path)
        # Each page is a child window with its own scripted GUI: draw those whose conditions hold, at their place.
        for name, block in renderer.sgui.items():
            if G.get(block, 'parent_scripted_gui') == 'USA_sv_board_gui' and renderer.ev.all(G.get(block, 'visible', []), state):
                place = G.get(renderer.window(name), 'position', [])
                renderer.ctx_sgui = block
                renderer.container(canvas, renderer.window(name), 24 + int(G.num(G.get(place, 'x'))), 24 + int(G.num(G.get(place, 'y'))),
                                   (0, 0, canvas.w, canvas.h), state)
        G.save_png(path, canvas.w, canvas.h, canvas.d)
        print('wrote', path)
        for line in sorted(set(renderer.report)):
            print('   ', line)


if __name__ == '__main__':
    main()
