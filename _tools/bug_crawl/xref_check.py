#!/usr/bin/env python3
"""Deterministic cross-reference checker for Cold War Iron Curtain.

Indexes definitions vs references across the mod (plus vanilla for the
folders the mod does not replace) and writes xref_report.md next to this file.

Usage:  python xref_check.py [--vanilla PATH]
No AI judgement: every finding comes from string/structure matching. Keys that
are built from parameters ($X$), variables ([..], var:, @) or event targets are
reported separately as "possibly dynamic".
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MOD = REPO / "Cold War Iron Curtain"
DEFAULT_VANILLA = Path(r"D:/SteamLibrary/steamapps/common/Hearts of Iron IV")

SKIP_DIRS = {"CWIC Backup", "_disabled", "_tools", ".git"}

# descriptor.mod replace_path entries: vanilla content in these is NOT loaded.
def replaced_paths() -> set[str]:
    out = set()
    desc = MOD / "descriptor.mod"
    if desc.exists():
        for m in re.finditer(r'replace_path\s*=\s*"([^"]+)"', desc.read_text("utf-8", "replace")):
            out.add(m.group(1).strip("/"))
    return out

# ---------------------------------------------------------------- tokenizer
TOKEN_RE = re.compile(r'''
    (?P<ws>[ \t\r\f\v\ufeff]+) |
    (?P<nl>\n) |
    (?P<comment>\#[^\n]*) |
    (?P<str>"(?:[^"\\\n]|\\.)*"?) |
    (?P<op><=|>=|!=|==|[{}=<>]) |
    (?P<word>[^\s{}=<>"#]+)
''', re.X)


class Node:
    __slots__ = ("key", "op", "value", "line", "children", "parent")

    def __init__(self, key, op, value, line, parent):
        self.key = key          # str or None (bare list item)
        self.op = op
        self.value = value      # str for scalars, None for blocks
        self.line = line
        self.children = None    # list for blocks
        self.parent = parent

    def iter(self):
        if self.children:
            for c in self.children:
                yield c
                yield from c.iter()

    def get(self, key):
        if self.children:
            for c in self.children:
                if c.key == key:
                    return c
        return None

    def getall(self, key):
        return [c for c in (self.children or []) if c.key == key]

    def scalar(self, key):
        c = self.get(key)
        return c.value if c is not None else None

    def ancestors(self):
        p = self.parent
        while p is not None:
            yield p
            p = p.parent


def tokenize(text):
    line = 1
    for m in TOKEN_RE.finditer(text):
        kind = m.lastgroup
        if kind == "nl":
            line += 1
            continue
        if kind in ("ws", "comment"):
            continue
        tok = m.group()
        if kind == "str":
            line_add = tok.count("\n")
            yield ("str", tok.strip('"'), line)
            line += line_add
            continue
        yield (kind, tok, line)


def parse(text):
    """Returns (root, brace_errors). Tolerant: never raises."""
    root = Node(None, None, None, 0, None)
    root.children = []
    stack = [(root, 0)]
    errors = []
    toks = list(tokenize(text))
    i = 0
    n = len(toks)
    while i < n:
        kind, tok, line = toks[i]
        cur = stack[-1][0]
        if tok == "}" and kind == "op":
            if len(stack) == 1:
                errors.append((line, "unmatched closing brace"))
            else:
                stack.pop()
            i += 1
            continue
        if tok == "{" and kind == "op":
            # anonymous block
            nd = Node(None, None, None, line, cur)
            nd.children = []
            cur.children.append(nd)
            stack.append((nd, line))
            i += 1
            continue
        if kind == "op":
            i += 1
            continue
        # word/str
        if i + 1 < n and toks[i + 1][0] == "op" and toks[i + 1][1] in ("=", "<", ">", "<=", ">=", "!=", "=="):
            op = toks[i + 1][1]
            if i + 2 < n:
                k2, t2, l2 = toks[i + 2]
                if k2 == "op" and t2 == "{":
                    nd = Node(tok, op, None, line, cur)
                    nd.children = []
                    cur.children.append(nd)
                    stack.append((nd, line))
                    i += 3
                    continue
                if k2 == "op" and t2 == "}":
                    cur.children.append(Node(tok, op, "", line, cur))
                    i += 2
                    continue
                cur.children.append(Node(tok, op, t2, line, cur))
                i += 3
                continue
            i += 2
            continue
        cur.children.append(Node(None, None, tok, line, cur))
        i += 1
    for nd, l in stack[1:]:
        errors.append((l, f"unclosed block '{nd.key or '{'}' opened here"))
    return root, errors


def read_text(p: Path) -> str:
    b = p.read_bytes()
    try:
        return b.decode("utf-8-sig")
    except UnicodeDecodeError:
        return b.decode("cp1252", "replace")

# ---------------------------------------------------------------- helpers
DYN_RE = re.compile(r"[\$\[\]@^]|^var:|^event_target:|^PREV|^ROOT|^FROM|^THIS|\?")


def is_dynamic(s: str) -> bool:
    return bool(s) and bool(DYN_RE.search(s))


def dyn_regex(s: str):
    """turn foo_$TAG$_bar / foo_[?x] into a regex for best-effort matching."""
    parts = re.split(r"(\$[^$]*\$|\[[^\]]*\]|@\S+)", s)
    rx = "".join(".+" if (p.startswith("$") or p.startswith("[") or p.startswith("@")) else re.escape(p) for p in parts if p)
    try:
        return re.compile("^" + rx + "$")
    except re.error:
        return None


UNLOADED = set()   # mod dirs under common/ that the engine does not read


def vanilla_common_subdirs(vanilla):
    out = set()
    if vanilla and (vanilla / "common").exists():
        for dp, dns, fns in os.walk(vanilla / "common"):
            out.add(Path(dp).relative_to(vanilla).as_posix())
    return out


def walk_files(base: Path, exts, sub=None):
    root = base / sub if sub else base
    if not root.exists():
        return
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        if base == MOD:
            rp = Path(dp).relative_to(MOD).as_posix()
            dns[:] = [d for d in dns if f"{rp}/{d}" not in UNLOADED]
        for fn in fns:
            if fn.lower().endswith(exts):
                yield Path(dp) / fn


def rel(p: Path) -> str:
    try:
        return p.relative_to(MOD).as_posix()
    except ValueError:
        return "VANILLA:" + p.as_posix()


class Ref:
    __slots__ = ("name", "file", "line")

    def __init__(self, name, file, line):
        self.name, self.file, self.line = name, file, line

# ---------------------------------------------------------------- main index
class Index:
    def __init__(self, vanilla: Path | None):
        self.vanilla = vanilla if vanilla and vanilla.exists() else None
        self.replaced = replaced_paths()
        self.brace_errors = []          # (file, line, msg)
        self.parsed = {}                # rel path -> root (mod only)
        # definitions
        self.events = {}                # id -> (file,line, triggered_only, has_trigger)
        self.namespaces = set()
        self.s_effects = {}
        self.s_triggers = {}
        self.focuses = {}
        self.ideas = {}
        self.decisions = {}
        self.decision_cats = {}
        self.sprites = {}
        self.loc = {}                   # key -> file
        self.loc_vanilla = set()
        self.sloc = set()               # scripted localisation names
        self.loc_funcs_vanilla = set()
        self.loc_entries = []           # (file,line,key,text) mod english
        # references
        self.ev_fired = defaultdict(list)
        self.flag_set = defaultdict(list)
        self.flag_chk = defaultdict(list)
        self.flag_clr = defaultdict(list)
        self.focus_refs = []
        self.idea_refs = []
        self.decision_refs = []
        self.sprite_refs = []
        self.loc_refs = []              # (key, file, line, kind)
        self.yesno_keys = []            # (key, file, line)
        self.block_calls = []           # (key, file, line)
        self.known_keys = set()
        self.vanilla_scripted = set()
        self.idea_tokens = set()

    # ------------------------------------------------------------ loading
    def load_mod_script(self):
        for sub in ("common", "events", "history"):
            for p in walk_files(MOD, (".txt",), sub):
                txt = read_text(p)
                root, errs = parse(txt)
                r = rel(p)
                for l, m in errs:
                    self.brace_errors.append((r, l, m))
                self.parsed[r] = root
        for sub in ("interface", "gfx", "map"):
            for p in walk_files(MOD, (".gui", ".gfx", ".txt"), sub):
                if sub == "map" and p.suffix == ".txt" and p.stat().st_size > 3_000_000:
                    continue
                txt = read_text(p)
                root, errs = parse(txt)
                r = rel(p)
                for l, m in errs:
                    self.brace_errors.append((r, l, m))
                if p.suffix in (".gfx", ".gui"):
                    self.parsed[r] = root

    def load_sprites(self, base: Path, tag):
        for p in walk_files(base, (".gfx",), "interface"):
            if tag == "vanilla":
                root, _ = parse(read_text(p))
            else:
                root = self.parsed.get(rel(p))
                if root is None:
                    continue
            for nd in root.iter():
                if nd.key and nd.key.lower() == "name" and nd.value and nd.value.startswith("GFX_"):
                    if nd.parent is not None and nd.parent.key and nd.parent.key.lower().endswith("type"):
                        self.sprites.setdefault(nd.value, rel(p))
        # gfx/*.gfx too (some mods put sprite files there)
        for p in walk_files(base, (".gfx",), "gfx"):
            root = self.parsed.get(rel(p)) if tag != "vanilla" else parse(read_text(p))[0]
            if root is None:
                continue
            for nd in root.iter():
                if nd.key and nd.key.lower() == "name" and nd.value and nd.value.startswith("GFX_"):
                    self.sprites.setdefault(nd.value, rel(p))

    LOC_RE = re.compile(r'^\s*([^\s:#"]+):\d*\s*"(.*)"?\s*$')

    def load_loc(self):
        mod_loc = MOD / "localisation"
        for p in walk_files(mod_loc, (".yml",)):
            name = p.name.lower()
            if "l_english" not in name:
                continue
            for ln, line in enumerate(read_text(p).splitlines(), 1):
                m = self.LOC_RE.match(line)
                if m and m.group(1) != "l_english":
                    self.loc.setdefault(m.group(1), rel(p))
                    self.loc_entries.append((rel(p), ln, m.group(1), m.group(2)))
        if self.vanilla:
            for p in walk_files(self.vanilla / "localisation", (".yml",)):
                if "l_english" not in p.name.lower():
                    continue
                for line in read_text(p).splitlines():
                    m = self.LOC_RE.match(line)
                    if m:
                        self.loc_vanilla.add(m.group(1))
                        for f in re.findall(r"\[([^\]\s]+)\]", m.group(2)):
                            self.loc_funcs_vanilla.add(f.split(".")[-1].split("|")[0])

    def load_vanilla_keys(self):
        """Every key vanilla uses with yes/no or a block = known engine keyword
        (excluding vanilla scripted effects/triggers, which the mod replaces)."""
        if not self.vanilla:
            return
        doc = self.vanilla / "documentation"
        for f in ("effects_documentation.md", "triggers_documentation.md", "modifiers_documentation.md"):
            fp = doc / f
            if fp.exists():
                for m in re.finditer(r"^###\s+([\w@\.]+)|^\* \[([\w@\.]+)\]", read_text(fp), re.M):
                    self.known_keys.add(m.group(1) or m.group(2))
        for sub in ("common/scripted_effects", "common/scripted_triggers"):
            for p in walk_files(self.vanilla, (".txt",), sub):
                root, _ = parse(read_text(p))
                for c in root.children:
                    if c.key:
                        self.vanilla_scripted.add(c.key)
        for sub in ("common", "events", "history", "interface"):
            for p in walk_files(self.vanilla, (".txt", ".gui", ".gfx"), sub):
                sp = p.relative_to(self.vanilla).as_posix()
                if sp.startswith(("common/scripted_effects", "common/scripted_triggers")):
                    continue
                root, _ = parse(read_text(p))
                for nd in root.iter():
                    if nd.key and (nd.children is not None or nd.value in ("yes", "no")):
                        self.known_keys.add(nd.key)
        self.known_keys -= self.vanilla_scripted - self._doc_keys()

    def _doc_keys(self):
        out = set()
        if not self.vanilla:
            return out
        doc = self.vanilla / "documentation"
        for f in ("effects_documentation.md", "triggers_documentation.md", "modifiers_documentation.md"):
            fp = doc / f
            if fp.exists():
                for m in re.finditer(r"^###\s+([\w@\.]+)|^\* \[([\w@\.]+)\]", read_text(fp), re.M):
                    out.add(m.group(1) or m.group(2))
        return out

    # ------------------------------------------------------------ definitions
    def collect_defs(self):
        for r, root in self.parsed.items():
            if r.startswith("events/"):
                for c in root.children:
                    if c.key == "add_namespace" and c.value:
                        self.namespaces.add(c.value)
                    if c.key and c.key.endswith("_event") and c.children is not None:
                        eid = c.scalar("id")
                        if eid:
                            tro = c.scalar("is_triggered_only") == "yes"
                            has_trig = c.get("trigger") is not None or c.get("mean_time_to_happen") is not None
                            if eid in self.events:
                                self.dup_events.append((eid, r, c.line, self.events[eid]))
                            self.events[eid] = (r, c.line, tro, has_trig, c.key)
            elif r.startswith("common/scripted_effects/"):
                for c in root.children:
                    if c.key and c.children is not None:
                        self.s_effects.setdefault(c.key, (r, c.line))
            elif r.startswith("common/scripted_triggers/"):
                for c in root.children:
                    if c.key and c.children is not None:
                        self.s_triggers.setdefault(c.key, (r, c.line))
            elif r.startswith("common/national_focus/"):
                for nd in root.iter():
                    if nd.key in ("focus", "shared_focus") and nd.children is not None:
                        fid = nd.scalar("id")
                        if fid:
                            self.focuses.setdefault(fid, (r, nd.line, nd))
            elif r.startswith("common/ideas/"):
                top = root.get("ideas")
                for ideas in root.getall("ideas"):
                    for cat in ideas.children or []:
                        for idea in cat.children or []:
                            if idea.key and idea.children is not None and idea.key not in ("law", "use_list_view", "designer"):
                                self.ideas.setdefault(idea.key, (r, idea.line, idea, cat.key))
            elif r.startswith("common/decisions/categories/"):
                for c in root.children:
                    if c.key and c.children is not None:
                        self.decision_cats.setdefault(c.key, (r, c.line, c))
            elif r.startswith("common/decisions/"):
                for cat in root.children:
                    if cat.key and cat.children is not None:
                        for d in cat.children:
                            if d.key and d.children is not None:
                                self.decisions.setdefault(d.key, (r, d.line, d, cat.key))
            elif r.startswith("common/characters/"):
                for nd in root.iter():
                    if nd.key == "idea_token" and nd.value:
                        self.idea_tokens.add(nd.value)
            elif r.startswith("common/scripted_localisation/"):
                for nd in root.iter():
                    if nd.key == "name" and nd.value and nd.parent is not None and nd.parent.key in ("defined_text", "scripted_loc"):
                        self.sloc.add(nd.value)

    # ------------------------------------------------------------ references
    EVENT_FIRE = {"country_event", "news_event", "state_event", "unit_leader_event",
                  "operative_leader_event", "character_event"}
    FLAG_OPS = {
        "set_country_flag": ("country", "set"), "has_country_flag": ("country", "chk"),
        "clr_country_flag": ("country", "clr"), "modify_country_flag": ("country", "set"),
        "set_global_flag": ("global", "set"), "has_global_flag": ("global", "chk"),
        "clr_global_flag": ("global", "clr"), "modify_global_flag": ("global", "set"),
        "set_state_flag": ("state", "set"), "has_state_flag": ("state", "chk"),
        "clr_state_flag": ("state", "clr"), "modify_state_flag": ("state", "set"),
        "set_character_flag": ("character", "set"), "has_character_flag": ("character", "chk"),
        "clr_character_flag": ("character", "clr"), "modify_character_flag": ("character", "set"),
        "set_unit_leader_flag": ("unit_leader", "set"), "has_unit_leader_flag": ("unit_leader", "chk"),
        "clr_unit_leader_flag": ("unit_leader", "clr"), "modify_unit_leader_flag": ("unit_leader", "set"),
        "set_project_flag": ("project", "set"), "has_project_flag": ("project", "chk"),
        "clr_project_flag": ("project", "clr"),
        "set_mio_flag": ("mio", "set"), "has_mio_flag": ("mio", "chk"), "clr_mio_flag": ("mio", "clr"),
    }
    FOCUS_KEYS = {"has_completed_focus", "complete_national_focus", "unlock_national_focus",
                  "focus_progress", "uncomplete_national_focus", "has_focus_tree"}
    IDEA_KEYS = {"add_ideas", "remove_ideas", "has_idea", "add_timed_idea", "modify_timed_idea",
                 "swap_ideas", "remove_ideas_with_trait", "has_idea_with_trait"}
    DEC_KEYS = {"activate_mission", "activate_decision", "unlock_decision_tooltip", "has_decision",
                "remove_mission", "has_active_mission", "remove_decision", "activate_targeted_decision",
                "unlock_decision_category_tooltip", "is_mission_active", "remove_targeted_decision",
                "has_targeted_decision"}
    LOC_FIELDS = {"custom_effect_tooltip", "tooltip", "localization_key", "loc_key"}

    def collect_refs(self):
        for r, root in self.parsed.items():
            in_events = r.startswith("events/")
            is_gui = r.endswith(".gui") or r.endswith(".gfx")
            for nd in root.iter():
                k = nd.key
                if k is None:
                    continue
                v = nd.value
                if is_gui:
                    if k.lower() in ("spritetype", "quadtexturesprite", "frameanimatedspritetype") and v and v.startswith("GFX_"):
                        self.sprite_refs.append(Ref(v, r, nd.line))
                    continue
                # events fired (skip top-level event definitions)
                if k in self.EVENT_FIRE and not (in_events and nd.parent is root):
                    if v and v not in ("yes", "no"):
                        self.ev_fired[v].append((r, nd.line))
                    elif nd.children is not None:
                        eid = nd.scalar("id")
                        if eid:
                            self.ev_fired[eid].append((r, nd.line))
                if k == "random_events" and nd.children is not None:
                    for c in nd.children:
                        if c.value and c.value not in ("0",) and "." in c.value:
                            self.ev_fired[c.value].append((r, c.line))
                if k == "events" and nd.children is not None and r.startswith("common/on_actions"):
                    for c in nd.children:
                        if c.key is None and c.value:
                            self.ev_fired[c.value].append((r, c.line))
                # flags
                if k in self.FLAG_OPS:
                    ftype, kind = self.FLAG_OPS[k]
                    names = []
                    if v and v not in ("yes", "no"):
                        names = [v]
                    elif nd.children is not None:
                        f = nd.scalar("flag")
                        if f:
                            names = [f]
                    store = {"set": self.flag_set, "chk": self.flag_chk, "clr": self.flag_clr}[kind]
                    for nm in names:
                        store[(ftype, nm)].append((r, nd.line))
                # focuses
                if k in self.FOCUS_KEYS and v and k != "has_focus_tree":
                    self.focus_refs.append((v, r, nd.line, k))
                if k in ("focus",) and v and nd.parent is not None and nd.parent.key in ("prerequisite", "mutually_exclusive", "available_if_capitulated", "OR", "AND"):
                    self.focus_refs.append((v, r, nd.line, f"{nd.parent.key}.focus"))
                if k == "focus" and v and nd.parent is not None and nd.parent.key in ("complete_national_focus", "unlock_national_focus", "has_completed_focus", "focus_progress"):
                    self.focus_refs.append((v, r, nd.line, nd.parent.key))
                # ideas
                if k in self.IDEA_KEYS:
                    if v and v not in ("yes", "no"):
                        if k not in ("remove_ideas_with_trait", "has_idea_with_trait"):
                            self.idea_refs.append((v, r, nd.line, k))
                    elif nd.children is not None:
                        if k in ("add_timed_idea", "modify_timed_idea"):
                            i = nd.scalar("idea")
                            if i:
                                self.idea_refs.append((i, r, nd.line, k))
                        elif k == "swap_ideas":
                            for kk in ("remove_idea", "add_idea"):
                                i = nd.scalar(kk)
                                if i:
                                    self.idea_refs.append((i, r, nd.line, f"swap_ideas.{kk}"))
                        elif k in ("add_ideas", "remove_ideas"):
                            for c in nd.children:
                                if c.key is None and c.value:
                                    self.idea_refs.append((c.value, r, c.line, k))
                # decisions
                if k in self.DEC_KEYS:
                    if v and v not in ("yes", "no"):
                        self.decision_refs.append((v, r, nd.line, k))
                    elif nd.children is not None:
                        d = nd.scalar("decision")
                        if d:
                            self.decision_refs.append((d, r, nd.line, k))
                # sprites
                if v and v.startswith("GFX_"):
                    self.sprite_refs.append(Ref(v, r, nd.line))
                # loc: explicit fields
                if k in self.LOC_FIELDS and v and v not in ("yes", "no"):
                    self.loc_refs.append((v, r, nd.line, k))
                if k in ("custom_trigger_tooltip", "custom_override_tooltip") and nd.children is not None:
                    t = nd.scalar("tooltip")
                    if t:
                        self.loc_refs.append((t, r, nd.line, k + ".tooltip"))
                if in_events:
                    if k in ("title", "desc") and nd.parent is not None and nd.parent.key and nd.parent.key.endswith("_event"):
                        if v:
                            self.loc_refs.append((v, r, nd.line, k))
                        elif nd.children is not None:
                            t = nd.scalar("text")
                            if t:
                                self.loc_refs.append((t, r, nd.line, k + ".text"))
                    if k == "name" and nd.parent is not None and nd.parent.key == "option" and v:
                        self.loc_refs.append((v, r, nd.line, "option.name"))
                # scripted effect/trigger calls & typo candidates
                if v in ("yes", "no"):
                    self.yesno_keys.append((k, r, nd.line))
                elif nd.children is not None:
                    self.block_calls.append((k, r, nd.line))

    # ------------------------------------------------------------ analysis
    def run(self):
        self.dup_events = []
        self.load_mod_script()
        self.load_sprites(MOD, "mod")
        if self.vanilla and "gfx" not in self.replaced:
            self.load_sprites(self.vanilla, "vanilla")
        self.load_loc()
        self.load_vanilla_keys()
        self.collect_defs()
        self.collect_refs()


# ---------------------------------------------------------------- report
def fmt_locs(locs, n=3):
    s = ", ".join(f"`{f}:{l}`" for f, l in locs[:n])
    if len(locs) > n:
        s += f" (+{len(locs) - n} more)"
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vanilla", default=str(DEFAULT_VANILLA))
    ap.add_argument("--out", default=str(HERE / "xref_report.md"))
    a = ap.parse_args()
    vpath = Path(a.vanilla)
    vdirs = vanilla_common_subdirs(vpath)
    if vdirs:
        for dp, dns, fns in os.walk(MOD / "common"):
            rp = Path(dp).relative_to(MOD).as_posix()
            if rp.count("/") >= 2 and rp not in vdirs and not any(rp.startswith(u + "/") for u in UNLOADED):
                UNLOADED.add(rp)
    ix = Index(vpath)
    ix.run()

    out = []
    W = out.append
    summary = []

    def section(title, rows, dyn_rows=None, header=None, limit=None):
        summary.append((title, len(rows), len(dyn_rows or [])))
        W(f"\n## {title}\n")
        W(f"Definite: **{len(rows)}**" + (f" · Possibly dynamic: **{len(dyn_rows)}**" if dyn_rows is not None else "") + "\n")
        if rows:
            if header:
                W(header)
            for row in (rows if limit is None else rows[:limit]):
                W(row)
            if limit is not None and len(rows) > limit:
                W(f"\n_…{len(rows) - limit} more rows truncated._\n")
        if dyn_rows:
            W("\n<details><summary>Possibly dynamic</summary>\n\n")
            for row in dyn_rows:
                W(row)
            W("\n</details>\n")

    # 1. unbalanced braces
    rows = [f"- `{f}:{l}` — {m}\n" for f, l, m in sorted(ix.brace_errors)]
    section("Unbalanced braces", rows)

    # 2. events
    rows, dyn = [], []
    for eid, locs in sorted(ix.ev_fired.items()):
        if eid in ix.events:
            continue
        row = f"- `{eid}` fired at {fmt_locs(locs)}\n"
        (dyn if is_dynamic(eid) else rows).append(row)
    section("Events fired but undefined", rows, dyn)

    rows = []
    for eid, (f, l, tro, has_trig, kind) in sorted(ix.events.items()):
        if eid in ix.ev_fired:
            continue
        if has_trig and not tro:
            continue  # fires on its own via trigger / MTTH
        rows.append(f"- `{eid}` ({kind}) defined `{f}:{l}`" + (" — is_triggered_only" if tro else " — no trigger/MTTH") + "\n")
    section("Events defined but never fired", rows)

    rows = [f"- `{eid}` at `{f}:{l}` also defined at `{o[0]}:{o[1]}`\n" for eid, f, l, o in ix.dup_events]
    section("Duplicate event ids", rows)

    rows = []
    for eid, (f, l, *_r) in sorted(ix.events.items()):
        ns = eid.rsplit(".", 1)[0]
        if "." in eid and ns not in ix.namespaces:
            rows.append(f"- `{eid}` at `{f}:{l}` — namespace `{ns}` never declared\n")
    section("Event ids without add_namespace", rows)

    # 3. scripted effects / triggers / unknown keywords
    known = ix.known_keys | set(ix.s_effects) | set(ix.s_triggers)
    tags = set()
    for p in walk_files(MOD, (".txt",), "common/country_tags"):
        for m in re.finditer(r"^\s*([A-Z0-9]{3})\s*=", read_text(p), re.M):
            tags.add(m.group(1))
    defined_names = set(ix.ideas) | set(ix.decisions) | set(ix.focuses) | set(ix.decision_cats)
    # database names defined by the mod (characters, units, equipment, ...): keys at depth <= 2
    SCRIPT_DIRS = ("common/scripted_effects", "common/scripted_triggers", "common/on_actions", "common/decisions",
                   "common/national_focus", "common/scripted_guis", "common/ideas")
    for r, root in ix.parsed.items():
        if not r.startswith("common/") or r.startswith(SCRIPT_DIRS):
            continue
        for c in root.children:
            if c.key:
                defined_names.add(c.key)
            for c2 in c.children or []:
                if c2.key:
                    defined_names.add(c2.key)
    rows, dyn = [], []
    agg = defaultdict(list)
    for k, f, l in ix.yesno_keys:
        if k in known or k in tags or k in defined_names or k.isdigit():
            continue
        if f.startswith(("history/",)) and k in defined_names:
            continue
        agg[k].append((f, l))
    for k, locs in sorted(agg.items()):
        row = f"- `{k} = yes/no` at {fmt_locs(locs)}\n"
        (dyn if is_dynamic(k) or ":" in k or "." in k else rows).append(row)
    section("Unknown `key = yes/no` (undefined scripted effect/trigger or silently ignored typo)", rows, dyn)

    # unknown keys used with a block, only inside effect/trigger-ish files, near-miss to known
    import difflib
    known_list = sorted(k for k in known if len(k) > 5)
    agg = defaultdict(list)
    for k, f, l in ix.block_calls:
        if k in known or k in tags or k.isdigit() or is_dynamic(k) or ":" in k or "." in k:
            continue
        if not f.startswith(("common/scripted_effects", "common/scripted_triggers", "common/on_actions",
                             "events/", "common/decisions", "common/national_focus", "common/scripted_guis")):
            continue
        agg[k].append((f, l))
    rows = []
    for k, locs in sorted(agg.items()):
        if k in defined_names or len(k) < 6:
            continue
        if all(f.startswith("common/scripted_guis") for f, _ in locs):
            continue  # gui element names
        if k.startswith("on_") and all(f.startswith("common/on_actions") for f, _ in locs):
            continue
        near = difflib.get_close_matches(k, known_list, n=1, cutoff=0.88)
        if near and near[0] != k:
            rows.append(f"- `{k} = {{…}}` at {fmt_locs(locs)} — did you mean `{near[0]}`?\n")
    section("Block keys that look like typos of a known effect/trigger", rows)

    # 4. flags
    def flag_match(name, pool):
        if name in pool:
            return True
        rx = dyn_regex(name)
        if rx:
            return any(rx.match(p) for p in pool)
        return False

    for ftype in ("country", "global", "state", "character", "unit_leader", "project", "mio"):
        set_names = {n for (t, n) in ix.flag_set if t == ftype}
        chk_names = {n for (t, n) in ix.flag_chk if t == ftype}
        clr_names = {n for (t, n) in ix.flag_clr if t == ftype}
        set_dyn = [n for n in set_names if is_dynamic(n)]
        chk_dyn = [n for n in chk_names if is_dynamic(n)]
        set_dyn_rx = [r for r in (dyn_regex(n) for n in set_dyn) if r]
        chk_dyn_rx = [r for r in (dyn_regex(n) for n in chk_dyn) if r]
        other_set = {n for (t, n) in ix.flag_set if t != ftype}
        rows, dyn = [], []
        for n in sorted(chk_names):
            if n in set_names:
                continue
            locs = ix.flag_chk[(ftype, n)]
            if is_dynamic(n):
                if not flag_match(n, set_names):
                    dyn.append(f"- `{n}` checked at {fmt_locs(locs)}\n")
                continue
            hint = ""
            if n in other_set:
                kinds = sorted({t for (t, nn) in ix.flag_set if nn == n})
                hint = f" — set as {'/'.join(kinds)} flag instead"
            if any(r.match(n) for r in set_dyn_rx):
                dyn.append(f"- `{n}` checked at {fmt_locs(locs)} (may match a dynamic set)\n")
            else:
                rows.append(f"- `{n}` checked at {fmt_locs(locs)}{hint}\n")
        section(f"{ftype} flags checked but never set", rows, dyn)
        rows, dyn = [], []
        for n in sorted(set_names):
            if n in chk_names:
                continue
            locs = ix.flag_set[(ftype, n)]
            if is_dynamic(n):
                if not flag_match(n, chk_names):
                    dyn.append(f"- `{n}` set at {fmt_locs(locs)}\n")
                continue
            if any(r.match(n) for r in chk_dyn_rx):
                dyn.append(f"- `{n}` set at {fmt_locs(locs)} (may match a dynamic check)\n")
            else:
                rows.append(f"- `{n}` set at {fmt_locs(locs)}" + (" (cleared too)" if n in clr_names else "") + "\n")
        section(f"{ftype} flags set but never checked", rows, dyn)

    # 5. focuses / ideas / decisions
    rows, dyn = [], []
    for v, f, l, k in ix.focus_refs:
        if v in ix.focuses:
            continue
        row = f"- `{v}` ({k}) at `{f}:{l}`\n"
        (dyn if is_dynamic(v) else rows).append(row)
    section("Focus references to undefined focuses", rows, dyn)

    all_ideas = set(ix.ideas) | ix.idea_tokens
    rows, dyn = [], []
    for v, f, l, k in ix.idea_refs:
        if v in all_ideas:
            continue
        row = f"- `{v}` ({k}) at `{f}:{l}`\n"
        (dyn if is_dynamic(v) else rows).append(row)
    section("Idea references to undefined ideas", rows, dyn)

    rows, dyn = [], []
    for v, f, l, k in ix.decision_refs:
        pool = set(ix.decision_cats) if k == "unlock_decision_category_tooltip" else set(ix.decisions)
        if v in pool:
            continue
        row = f"- `{v}` ({k}) at `{f}:{l}`\n"
        (dyn if is_dynamic(v) else rows).append(row)
    section("Decision references to undefined decisions", rows, dyn)

    rows = []
    for d, (f, l, nd, cat) in sorted(ix.decisions.items()):
        if cat not in ix.decision_cats:
            rows.append(f"- decision `{d}` at `{f}:{l}` is in undefined category `{cat}`\n")
    section("Decisions in undefined categories", rows)

    # 6. sprites
    rows, dyn = [], []
    seen = set()
    for r in ix.sprite_refs:
        if r.name in ix.sprites:
            continue
        key = (r.name, r.file, r.line)
        if key in seen:
            continue
        seen.add(key)
        row = f"- `{r.name}` at `{r.file}:{r.line}`\n"
        (dyn if is_dynamic(r.name) else rows).append(row)
    # implicit sprites: idea pictures and decision icons
    for idea, (f, l, nd, cat) in ix.ideas.items():
        pic = nd.scalar("picture")
        if cat in ("hidden_ideas",):
            continue
        if pic:
            cands = [pic, "GFX_idea_" + pic] if not pic.startswith("GFX_") else [pic]
            if not any(c in ix.sprites for c in cands):
                (dyn if is_dynamic(pic) else rows).append(f"- idea `{idea}` picture `{pic}` (GFX_idea_{pic}) at `{f}:{l}`\n")
    for d, (f, l, nd, cat) in ix.decisions.items():
        ic = nd.scalar("icon")
        if ic:
            cands = [ic] if ic.startswith("GFX_") else ["GFX_decision_" + ic, ic]
            if not any(c in ix.sprites for c in cands):
                (dyn if is_dynamic(ic) else rows).append(f"- decision `{d}` icon `{ic}` at `{f}:{l}`\n")
    for fid, (f, l, nd) in ix.focuses.items():
        ic = nd.scalar("icon")
        if ic and not ic.startswith("GFX_") and ic not in ix.sprites:
            (dyn if is_dynamic(ic) else rows).append(f"- focus `{fid}` icon `{ic}` at `{f}:{l}`\n")
    section("Sprites referenced but not defined", rows, dyn)

    # 7. localisation
    all_loc = set(ix.loc) | ix.loc_vanilla
    agg = defaultdict(list)
    for v, f, l, k in ix.loc_refs:
        if not v or v in all_loc or " " in v:
            continue
        agg[v].append((f, l))
    rows, dyn = [], []
    for v, locs in sorted(agg.items()):
        row = f"- `{v}` at {fmt_locs(locs, 2)}\n"
        (dyn if is_dynamic(v) else rows).append(row)
    section("Explicit localisation keys missing (english, distinct keys)", rows, dyn)

    rows = []
    for fid, (f, l, nd) in sorted(ix.focuses.items()):
        name = nd.scalar("text") or fid
        if name not in all_loc:
            rows.append(f"- focus `{name}` at `{f}:{l}`\n")
    for idea, (f, l, nd, cat) in sorted(ix.ideas.items()):
        if cat == "hidden_ideas":
            continue
        name = nd.scalar("name") or idea
        if name not in all_loc and not is_dynamic(name):
            rows.append(f"- idea `{name}` at `{f}:{l}`\n")
    for d, (f, l, nd, cat) in sorted(ix.decisions.items()):
        name = nd.scalar("name") or d
        if name not in all_loc and not is_dynamic(name):
            rows.append(f"- decision `{name}` at `{f}:{l}`\n")
    for c, (f, l, nd) in sorted(ix.decision_cats.items()):
        if c not in all_loc:
            rows.append(f"- decision category `{c}` at `{f}:{l}`\n")
    section("Implicit name localisation missing (focus/idea/decision/category)", rows)

    # scripted loc functions
    known_funcs = ix.sloc | ix.loc_funcs_vanilla
    agg = defaultdict(list)
    for f, l, key, text in ix.loc_entries:
        for m in re.findall(r"\[([^\]\s]+)\]", text):
            if m.startswith("?") or m.startswith("!") or "$" in m:
                continue
            fn = m.split("|")[0].split(".")[-1]
            if not re.fullmatch(r"[A-Za-z_]\w*", fn or "") or fn in known_funcs or fn in ix.loc:
                continue
            agg[fn].append((f, l))
    rows = [f"- `[{fn}]` at {fmt_locs(locs)}\n" for fn, locs in sorted(agg.items())]
    section("Localisation calls to undefined scripted localisation / loc functions", rows)

    # write
    head = [
        "# Phase 1 — cross-reference report\n",
        "Generated by `_tools/bug_crawl/xref_check.py` (deterministic, no AI). ",
        f"Vanilla indexed from `{ix.vanilla}` for non-replaced folders (localisation, gfx, interface) and engine keywords.\n\n",
        f"Indexed: {len(ix.parsed)} script files, {len(ix.events)} events, {len(ix.s_effects)} scripted effects, "
        f"{len(ix.s_triggers)} scripted triggers, {len(ix.focuses)} focuses, {len(ix.ideas)} ideas, "
        f"{len(ix.decisions)} decisions, {len(ix.sprites)} sprites, {len(ix.loc)} mod english loc keys.\n\n",
        "| Check | Definite | Possibly dynamic |\n|---|---:|---:|\n",
    ]
    for t, n, d in summary:
        head.append(f"| {t} | {n} | {d} |\n")
    Path(a.out).write_text("".join(head) + "".join(out), encoding="utf-8")
    print("\n".join(f"{n:6d} {d:6d}  {t}" for t, n, d in summary))


if __name__ == "__main__":
    main()
