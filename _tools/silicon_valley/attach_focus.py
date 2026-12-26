"""Attach the technology branch of each decade to the USA focus trees of that decade.

    python -B _tools/silicon_valley/attach_focus.py            write the one line into every tree that lacks it
    python -B _tools/silicon_valley/attach_focus.py --check    report trees without their decade's branch; change nothing
    python -B _tools/silicon_valley/attach_focus.py --detach   take the lines out again

Each tree gets `shared_focus = USA_sv_f<decade>_root` after its other shared_focus lines. Nothing else in a tree file
is touched, and its line endings are kept. The branches themselves are written by build_board.py from focuses.json.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import board_focus  # noqa: E402


def main():
    keys = {decade["key"] for decade in board_focus.load()["decades"]}
    if "--check" in sys.argv[1:]:
        found = board_focus.problems(keys)
        for line in found:
            print(line)
        print(f"{'FAIL' if found else 'OK'}: {len(board_focus.tree_files())} tree files, {len(found)} problems")
        return 1 if found else 0
    changed = 0
    for path in board_focus.tree_files():
        data = path.read_bytes()
        new = board_focus.attach(data, path.name, set() if "--detach" in sys.argv[1:] else keys)
        if new != data:
            path.write_bytes(new)
            changed += 1
    print(f"changed {changed} of {len(board_focus.tree_files())} tree files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
