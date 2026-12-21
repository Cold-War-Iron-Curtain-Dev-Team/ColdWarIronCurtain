"""Wires the photographs listed in photos.tsv into the case-file sheets.

photos.tsv (beside this script, tab-separated, one photograph a line) is the one
list of the photographs clipped to case-file sheets: which sheet, the source
picture and where its print starts, the caption typed under it, and its author,
licence and source. make_case_file_art.ps1 -Photos <folder> draws the cards from
it; this script writes everything else that depends on it:

  - the sprites, between the markers in interface/CWIC_case_files.gfx;
  - one icon a photograph, between the markers in the MKULTRA and Directorate
    sheet windows (interface/USA_MKUltra_GUI.gui, WP_Psychotronics_gui.gui);
  - the trigger that shows each icon on its own file, between the markers in
    common/scripted_guis/USA_MKUltra_gui.txt and WP_Psychotronics_gui.txt;
  - common/scripted_triggers/CWIC_case_file_photos_triggers.txt (which files
    have a photograph; the others show the empty mount);
  - common/scripted_localisation/CWIC_case_file_photos_scripted_localisation.txt
    (the caption of the file taken out);
  - localisation/english/CWIC_case_file_photos_l_english.yml (captions, and the
    credit shown when the pointer rests on a photograph);
  - CWIC Backup/documentation/Case_File_Picture_Credits.md.

The "folder" column is mk (MKULTRA), wp (the Directorate) or ops (Black
Operations, whose icons are placed by hand in CWIC_Espionage_case_files.gui;
only its credit text and its line in the credits list come from here).

usage, from the repository root:
    python -I -B _tools/assets/case_files/apply_photos.py            write
    python -I -B _tools/assets/case_files/apply_photos.py --check    report what is out of date, exit 1
"""
import io
import os
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
MOD = os.path.join(ROOT, 'Cold War Iron Curtain')
BEGIN, END = '# BEGIN generated photographs', '# END generated photographs'
NOTE = 'Written by _tools/assets/case_files/apply_photos.py from photos.tsv. Do not edit by hand.'

FOLDERS = {
    # folder: icon name stem, sprite stem, selected-record variable, icon position, window file, scripted GUI file, sheet name
    'mk': ('USA_mkultra_photo_', 'GFX_mkultra_photo_', 'USA_mkultra_selected_record', (420, 208),
           'interface/USA_MKUltra_GUI.gui', 'common/scripted_guis/USA_MKUltra_gui.txt', 'MKULTRA file'),
    'wp': ('WP_psych_photo_', 'GFX_wp_photo_', 'WP_psych_selected_record', (420, 154),
           'interface/WP_Psychotronics_gui.gui', 'common/scripted_guis/WP_Psychotronics_gui.txt', 'Directorate file'),
}


def rows():
    out = []
    with io.open(os.path.join(HERE, 'photos.tsv'), encoding='utf-8-sig', newline='') as f:
        lines = [ln.rstrip('\r\n') for ln in f if ln.strip()]
    head = lines[0].split('\t')
    for ln in lines[1:]:
        r = dict(zip(head, ln.split('\t')))
        assert len(ln.split('\t')) == len(head), 'photos.tsv: wrong number of columns: ' + ln[:60]
        assert r['folder'] in ('mk', 'wp', 'ops'), r
        r['record'] = int(r['record'])
        r['stem'] = os.path.splitext(r['card'])[0]
        r['key'] = 'CWIC_' + r['stem']
        out.append(r)
    out.sort(key=lambda r: (r['folder'], r['record']))
    return out


def loc_text(s):
    """Text safe inside a localisation string: no quotes, brackets or dollar
    signs, and only characters the game's fonts are sure to have."""
    s = s.replace('"', "'").replace('[', '(').replace(']', ')').replace('$', '')
    kept = []
    for ch in s:
        if ord(ch) < 256:
            kept.append(ch)
        else:
            kept.append(''.join(c for c in unicodedata.normalize('NFKD', ch) if ord(c) < 128))
    return ''.join(kept).strip()


def crlf(s):
    return s.replace('\r\n', '\n').replace('\n', '\r\n')


def between(text, new, path):
    """Replaces what stands between the two marker lines, keeping their indent."""
    assert text.count(BEGIN) == 1 and text.count(END) == 1, 'markers missing in ' + path
    i = text.index(BEGIN)
    j = text.index(END)
    line_start = text.rfind('\n', 0, i) + 1
    indent = text[line_start:i]
    body = ''.join(indent + ln + '\r\n' if ln else '\r\n' for ln in new)
    return text[:i] + BEGIN + '\r\n' + body + indent + text[j:]


def build(rs):
    files = {}

    def read(rel):
        return io.open(os.path.join(MOD, rel), encoding='utf-8-sig', newline='').read()

    # sprites
    rel = 'interface/CWIC_case_files.gfx'
    new = []
    for r in rs:
        if r['folder'] == 'ops':
            continue
        sprite = FOLDERS[r['folder']][1] + '%02d' % r['record']
        new += ['spriteType = {', '\tname = "%s"' % sprite, '\ttexturefile = "gfx/GUI/case_files/%s"' % r['card'], '}']
    files[rel] = between(read(rel), new, rel)

    # icons and the triggers that show them
    for folder, (icon, sprite, var, (x, y), gui, sgui, _) in FOLDERS.items():
        mine = [r for r in rs if r['folder'] == folder]
        new = []
        for r in mine:
            n = '%02d' % r['record']
            new += ['iconType = {', '\tname = "%s%s"' % (icon, n), '\tspriteType = "%s%s"' % (sprite, n),
                    '\tposition = { x = %d y = %d }' % (x, y), '\tpdx_tooltip = "%s_tt"' % r['key'], '}']
        files[gui] = between(read(gui), new, gui)
        new = ['%s%02d_visible = { check_variable = { %s = %d } }' % (icon, r['record'], var, r['record']) for r in mine]
        files[sgui] = between(read(sgui), new, sgui)

    # which files have a photograph
    t = ['# Which case files have a photograph clipped to the sheet; the others show the',
         '# empty mount. ' + NOTE, '']
    for folder, name in (('mk', 'USA_mkultra_has_photo_trigger'), ('wp', 'WP_psych_has_photo_trigger')):
        var = FOLDERS[folder][2]
        mine = [r for r in rs if r['folder'] == folder]
        t.append(name + ' = {')
        if mine:
            t.append('\tOR = {')
            t += ['\t\tcheck_variable = { %s = %d }' % (var, r['record']) for r in mine]
            t.append('\t}')
        else:
            t.append('\talways = no')
        t += ['}', '']
    files['common/scripted_triggers/CWIC_case_file_photos_triggers.txt'] = '\r\n'.join(t[:-1]) + '\r\n'

    # captions
    t = ['# The caption typed under the photograph of the case file taken out.', '# ' + NOTE, '']
    for folder, name in (('mk', 'GetUSA_MKUltraPhotoCaption'), ('wp', 'GetWPPsychPhotoCaption')):
        var = FOLDERS[folder][2]
        t += ['defined_text = {', '\tname = ' + name]
        t += ['\ttext = { trigger = { check_variable = { %s = %d } } localization_key = %s }' % (var, r['record'], r['key'])
              for r in rs if r['folder'] == folder]
        t += ['\ttext = { localization_key = CWIC_case_photo_none }', '}', '']
    files['common/scripted_localisation/CWIC_case_file_photos_scripted_localisation.txt'] = '\r\n'.join(t[:-1]) + '\r\n'

    # text
    t = ['l_english:', ' # ' + NOTE,
         ' CWIC_case_photo_none: "No photograph is held on this file."']
    for r in rs:
        t.append(' %s: "%s"' % (r['key'], loc_text(r['caption'])))
        t.append(' %s_tt: "§YPhotograph§!\\n%s\\n§g%s. %s. Wikimedia Commons.§!"' % (
            r['key'], loc_text(r['shows']).rstrip('.') + '.', loc_text(r['author']).rstrip('.'), loc_text(r['licence']).rstrip('.')))
    files['localisation/english/CWIC_case_file_photos_l_english.yml'] = '\ufeff' + '\r\n'.join(t) + '\r\n'

    # credits
    sheet = {'mk': 'MKULTRA file %d', 'wp': 'Directorate file %d', 'ops': 'Black Operations file %d'}
    t = ['# Picture credits: the photographs on the case-file sheets', '',
         'Each case-file sheet (MKULTRA, the Directorate, Black Operations) has a photograph clipped to it,',
         'or an empty mount where the file has none. The cards are 212 x 132 pictures in',
         '`Cold War Iron Curtain/gfx/GUI/case_files/`, drawn by',
         '`_tools/assets/case_files/make_case_file_art.ps1 -Photos <folder>` from the photographs listed in',
         '`_tools/assets/case_files/photos.tsv`, each taken from Wikimedia Commons. The photographs',
         'themselves are not kept in the repository. In game the credit below is shown when the pointer',
         'rests on a photograph. This list is written from photos.tsv by',
         '`_tools/assets/case_files/apply_photos.py`.', '',
         '| Picture file | Sheet | Shows | Author | Licence | Source |', '| --- | --- | --- | --- | --- | --- |']
    for r in rs:
        t.append('| `%s` | %s | %s | %s | %s | %s |' % (
            r['card'], sheet[r['folder']] % r['record'], r['shows'].replace('|', '/'), r['author'].replace('|', '/'),
            r['licence'].replace('|', '/'), r['source']))
    files[os.path.join('..', 'CWIC Backup', 'documentation', 'Case_File_Picture_Credits.md')] = '\r\n'.join(t) + '\r\n'
    return files


def main():
    check = '--check' in sys.argv[1:]
    stale = []
    for rel, text in sorted(build(rows()).items()):
        path = os.path.normpath(os.path.join(MOD, rel))
        old = io.open(path, encoding='utf-8', newline='').read() if os.path.exists(path) else None
        if old is not None and old.startswith('\ufeff') and not text.startswith('\ufeff'):
            text = '\ufeff' + text
        if old == text:
            continue
        stale.append(os.path.relpath(path, ROOT))
        if not check:
            io.open(path, 'w', encoding='utf-8', newline='').write(text)
    if check:
        print('out of date: ' + ', '.join(stale) if stale else 'photographs are wired in and current')
        sys.exit(1 if stale else 0)
    print('wrote ' + ', '.join(stale) if stale else 'nothing to change')


if __name__ == '__main__':
    main()
