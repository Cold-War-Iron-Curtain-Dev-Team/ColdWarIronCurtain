"""Resolve the conflicts that merging development-branch into mkultra-dev produces.

Why a tool: the main branch reordered whole localisation files ("loc rework"). Git then
reports each line this branch corrected as deleted on one side and changed on the other, and
quietly keeps the main branch's moved copy with the old text. Taking "ours" in the conflict
hunks leaves every such key defined twice; taking "theirs" loses the corrections. The
question git cannot answer is asked per key instead:

    localisation file   the main branch's layout is kept; a key's text is this branch's
                        where this branch changed it since the merge base; keys this branch
                        added are appended; keys this branch removed are removed. A key both
                        sides changed differently, or one the main branch removed and this
                        branch changed, is kept with this branch's text and listed.
    script file         each conflict hunk is replaced by this branch's side, and only when
                        every line of the main branch's side is still present in it (this
                        branch wrapped the lines, it did not replace them). Otherwise the
                        file is left alone and reported.

Run it from the repository root while the merge is stopped on its conflicts:

    git merge origin/development-branch
    python -I -B _tools/intelligence/resolve_dev_merge.py            report only
    python -I -B _tools/intelligence/resolve_dev_merge.py --write    write the resolved files
    (look at the report and the diff, run the five suites, then git add the files and commit)

The three versions are read from the index stages of the stopped merge (:1 base, :2 this
branch, :3 main). Outside a merge, name them: --base REV --ours REV --theirs REV, and
--root DIR to write somewhere other than the repository (a rehearsal copy).
It never runs a git command that changes anything.
"""
import argparse
import io
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
MOD = 'Cold War Iron Curtain'
LOC_FILES = (
    MOD + '/localisation/english/lar_operations_l_english.yml',
    MOD + '/localisation/english/IC_Gladio_l_english.yml',
)
SCRIPT_FILES = (
    MOD + '/common/on_actions/on_startup_defines.txt',
)
KEY = re.compile(r'^(\s*)([A-Za-z0-9_.\-]+):(\d*)(\s*)"(.*)"(\s*(?:#.*)?)$')
ADDED_NOTE = ' # Keys added on mkultra-dev (appended by _tools/intelligence/resolve_dev_merge.py).'


def git_show(spec):
    try:
        return subprocess.check_output(['git', 'show', spec], cwd=REPO, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        return None


def versions(path, args):
    if args.base:
        specs = ['%s:%s' % (r, path) for r in (args.base, args.ours, args.theirs)]
    else:
        specs = [':%d:%s' % (n, path) for n in (1, 2, 3)]
    return [git_show(s) for s in specs]


def keys_of(raw):
    """-> ordered {key: text}"""
    d = {}
    for line in raw.decode('utf-8-sig', 'replace').replace('\r\n', '\n').split('\n'):
        m = KEY.match(line)
        if m:
            d[m.group(2)] = m.group(5)
    return d


def merge_loc(path, args):
    base, ours, theirs = versions(path, args)
    if None in (base, ours, theirs):
        return None, ['%s: not in conflict (no three versions to read); nothing done' % path]
    B, O, T = keys_of(base), keys_of(ours), keys_of(theirs)
    text = theirs.decode('utf-8')
    bom = text.startswith(u'﻿')
    nl = '\r\n' if '\r\n' in text else '\n'
    notes, out = [], []
    taken = both = removed = 0
    for line in text.split(nl):
        m = KEY.match(line)
        if not m:
            out.append(line)
            continue
        k = m.group(2)
        if k in B and k not in O:                       # this branch removed the key
            if T[k] == B[k]:
                removed += 1
                continue
            notes.append('  kept %s: removed here, but the main branch changed its text' % k)
        elif k in O and (k not in B or O[k] != B[k]) and O[k] != T[k]:   # this branch's text
            if k in B and T[k] != B[k]:
                both += 1
                notes.append('  %s: changed on both sides differently; this branch\'s text kept' % k)
            if k not in B:
                notes.append('  %s: added on both sides with different text; this branch\'s text kept' % k)
            taken += 1
            line = '%s%s:%s%s"%s"%s' % (m.group(1), k, m.group(3), m.group(4), O[k], m.group(6))
        out.append(line)
    added = [k for k in O if k not in T and k not in B]
    revived = [k for k in O if k not in T and k in B and O[k] != B[k]]
    followed = [k for k in O if k not in T and k in B and O[k] == B[k]]
    if added or revived:
        while out and out[-1] == '':
            out.pop()
        out += ['', ADDED_NOTE]
        ours_lines = {}
        for line in ours.decode('utf-8-sig', 'replace').replace('\r\n', '\n').split('\n'):
            m = KEY.match(line)
            if m:
                ours_lines[m.group(2)] = line.rstrip()
        out += [ours_lines[k] for k in added + revived]
        out.append('')
    for k in revived:
        notes.append('  kept %s: the main branch removed it, this branch had changed it' % k)
    result = nl.join(out)
    # the result must hold exactly the keys and texts the rule promises
    want = dict(T)
    for k in list(want):
        if k in B and k not in O and T[k] == B[k]:
            del want[k]
        elif k in O and (k not in B or O[k] != B[k]):
            want[k] = O[k]
    for k in added + revived:
        want[k] = O[k]
    got = keys_of(result.encode('utf-8'))
    if got != want:
        return None, ['%s: internal check failed (%d keys differ); nothing written' % (path, len(set(got.items()) ^ set(want.items())))]
    lines_with_key = sum(1 for l in out if KEY.match(l))
    if lines_with_key != len(got):
        return None, ['%s: a key would be defined twice; nothing written' % path]
    head = ['%s: main layout kept (%d keys); %d texts from this branch, %d keys appended, %d keys removed; '
            '%d keys the main branch removed and this branch never touched stay removed%s' % (
                path.split('/')[-1], len(T), taken, len(added) + len(revived), removed, len(followed),
                '; %d changed on both sides' % both if both else '')]
    return ((u'﻿' if bom and not result.startswith(u'﻿') else '') + result).encode('utf-8'), head + notes


def merge_script(path, args):
    target = os.path.join(args.root, path)
    if args.base:
        # outside a merge the conflicted text has to be made: ask git, in memory
        try:
            raw = subprocess.run(['git', 'merge-file', '-p', '--object-id',
                                  '%s:%s' % (args.ours, path), '%s:%s' % (args.base, path), '%s:%s' % (args.theirs, path)],
                                 cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
        except OSError:
            raw = b''
    else:
        raw = io.open(target, 'rb').read() if os.path.isfile(target) else b''
    text = raw.decode('latin-1')                 # byte for byte, whatever the file's encoding
    # the middle group skips the base section that the diff3 conflict styles add
    pat = re.compile(r'^<<<<<<< [^\n]*\n(.*?)(?:^\|\|\|\|\|\|\|[^\n]*\n.*?)?^=======\r?\n(.*?)^>>>>>>> [^\n]*\n', re.S | re.M)
    hunks = list(pat.finditer(text))
    if not hunks:
        return None, ['%s: no conflict markers; nothing done' % path]
    # git merge-file puts this branch first; a stopped merge does too (HEAD first)
    notes = []
    for m in hunks:
        first, second = m.group(1), m.group(2)
        ours_side, theirs_side = first, second
        missing = [l.strip() for l in theirs_side.split('\n') if l.strip() and l.strip() not in {x.strip() for x in ours_side.split('\n')}]
        if missing:
            return None, ['%s: a hunk of the main branch has lines this branch does not keep (first: %r); resolve it by hand' % (path, missing[0][:80])]
        notes.append('  hunk: %d lines of the main branch are all inside this branch\'s %d lines' % (
            theirs_side.count('\n'), ours_side.count('\n')))
    result = pat.sub(lambda m: m.group(1), text)
    return result.encode('latin-1'), ['%s: %d hunk(s) resolved to this branch\'s side' % (path.split('/')[-1], len(hunks))] + notes


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--write', action='store_true', help='write the resolved files (default: report only)')
    ap.add_argument('--base')
    ap.add_argument('--ours')
    ap.add_argument('--theirs')
    ap.add_argument('--root', default=REPO, help='where to write (default: the repository)')
    args = ap.parse_args()
    if bool(args.base) != bool(args.ours) or bool(args.base) != bool(args.theirs):
        ap.error('give --base, --ours and --theirs together, or none of them')
    failed = False
    for path, fn in [(p, merge_loc) for p in LOC_FILES] + [(p, merge_script) for p in SCRIPT_FILES]:
        data, notes = fn(path, args)
        print('\n'.join(notes))
        if data is None:
            failed = failed or 'nothing done' not in notes[0]
            continue
        if args.write:
            target = os.path.join(args.root, path)
            io.open(target, 'wb').write(data)
            print('  written: %s' % target)
    if not args.write:
        print('report only; nothing written (use --write)')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
