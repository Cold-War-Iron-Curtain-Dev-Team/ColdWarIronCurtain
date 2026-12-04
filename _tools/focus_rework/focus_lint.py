#!/usr/bin/env python3
"""Focus-tree rework lint (Focus_Tree_Rework_Swarm_Prompt.md section 9, plus batch-2 checks).

    python _tools/focus_rework/focus_lint.py --build-cache          # once (slow: indexes mod + vanilla)
    python _tools/focus_rework/focus_lint.py FILE [FILE ...]        # lint touched files (paths relative to the mod folder or absolute)
    python _tools/focus_rework/focus_lint.py --json out.json FILE.. # also write results/counts

Exit code 1 when any FAIL is reported. Touched files are re-read from disk, so
definitions they add are seen; definitions others add after the cache was built
are not (rebuild the cache if in doubt).
"""
from __future__ import annotations

import argparse
import json
import pickle
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MOD = REPO / "Cold War Iron Curtain"
CACHE = HERE / ".lint_cache.pkl"
sys.path.insert(0, str(REPO / "_tools" / "bug_crawl"))
sys.setrecursionlimit(20000)
from xref_check import Index, parse, read_text, DEFAULT_VANILLA, is_dynamic  # noqa: E402

PROVINCE_BUILDINGS = {"bunker", "coastal_bunker", "naval_base", "naval_base_spawn", "coastal_bunker_spawn"}
MONEY = {"cwic_change_money", "add_money_with_tooltip_effect"}
MONEY_VARS = {"currentMoney"}
INFLUENCE_RE = re.compile(r"change_(?:domestic_)?influence_percentage|(?:boost|decrease)_domestic_influence_\d+_percent|influence_array")
REMOVED_RE = re.compile(r"^(policy_\w+_temp_\d+\w*|pop\w*dev\w*|Upgrade_\w+_State_effect|\w+_budget|Volunteer_Allowance|Special_Exception\w*|Enable_\w+_Volunteers)$")
OLD_SOCIAL_STEPS = {"increase_union_policy", "increase_media_rights", "increase_women_policy", "increase_saga_rights",
                    "increase_Free_Market_Economy", "increase_State_Directed_Economy"}
SPHERE_VARS = {"Sphere_Leader", "Is_In_Sphere", "sphere_tag_list"}
TAG_KEYS = {"tag", "original_tag", "target", "country", "who", "exists", "has_war_with", "is_subject_of",
            "is_in_faction_with", "has_guaranteed", "is_puppet_of", "controller", "owner", "is_owned_by",
            "is_controlled_by", "has_opinion", "has_non_aggression_pact_with", "giver", "receiver"}
TAG_RE = re.compile(r"^[A-Z][A-Z0-9]{2}$")
NOT_TAGS = {"AND", "NOT", "OR", "NOR_", "ROOT", "THIS", "PREV", "FROM", "ALL", "ANY", "YES"}


# ----------------------------------------------------------------- cache
def build_cache():
    ix = Index(DEFAULT_VANILLA)
    ix.run()
    tags = set()
    for p in (MOD / "common/country_tags").glob("*.txt"):
        for m in re.finditer(r"^\s*([A-Z][A-Z0-9]{2})\s*=", read_text(p), re.M):
            tags.add(m.group(1))
    if ix.vanilla:
        for p in (ix.vanilla / "common/country_tags").glob("*.txt"):
            if "common/country_tags" in ix.replaced:
                break
            for m in re.finditer(r"^\s*([A-Z][A-Z0-9]{2})\s*=", read_text(p), re.M):
                tags.add(m.group(1))
    def top_keys(sub):
        out = set()
        for r, root in ix.parsed.items():
            if r.startswith(sub):
                for c in root.children:
                    if c.key == "opinion_modifiers" and c.children is not None:
                        out |= {cc.key for cc in c.children if cc.key and cc.children is not None}
                    elif c.key and c.children is not None:
                        out.add(c.key)
        if sub == "common/opinion_modifiers/" and ix.vanilla and "common/opinion_modifiers" not in ix.replaced:
            for p in (ix.vanilla / "common/opinion_modifiers").glob("*.txt"):
                r0, _ = parse(read_text(p))
                for c in r0.children:
                    if c.key == "opinion_modifiers":
                        out |= {cc.key for cc in c.children or [] if cc.key}
        return out
    opinion = top_keys("common/opinion_modifiers/")
    dynmods = top_keys("common/dynamic_modifiers/")
    moddefs = top_keys("common/modifier_definitions/")
    buildings = set()
    for r, root in ix.parsed.items():
        if r.startswith("common/buildings/"):
            b = root.get("buildings")
            for c in (b.children if b else []):
                if c.key and c.children is not None:
                    buildings.add(c.key)
    techs = set()
    for r, root in ix.parsed.items():
        if r.startswith("common/technologies/"):
            t = root.get("technologies")
            for c in (t.children if t else []):
                if c.key and c.children is not None:
                    techs.add(c.key)
    chars = set()
    for r, root in ix.parsed.items():
        if r.startswith("common/characters/"):
            c0 = root.get("characters")
            for c in (c0.children if c0 else []):
                if c.key:
                    chars.add(c.key)
    tree_ids, focus_files = set(), defaultdict(list)
    for r, root in ix.parsed.items():
        if r.startswith("common/national_focus/") and r.count("/") == 2:
            for t in root.getall("focus_tree"):
                tid = t.scalar("id")
                if tid:
                    tree_ids.add(tid)
            for nd in root.iter():
                if nd.key in ("focus", "shared_focus") and nd.children is not None and nd.scalar("id"):
                    focus_files[nd.scalar("id")].append(r)
    stubs = set()
    for r, root in ix.parsed.items():
        if r.endswith("zz_unimplemented_placeholder_effects.txt"):
            stubs |= {c.key for c in root.children if c.key}
    # mod modifier tokens from vanilla docs
    modtokens = set(moddefs)
    if ix.vanilla:
        doc = ix.vanilla / "documentation/modifiers_documentation.md"
        if doc.exists():
            modtokens |= set(re.findall(r"^###\s+([\w@\.]+)", read_text(doc), re.M))
    focus_refs = [(v, r, l, k) for v, r, l, k in ix.focus_refs]
    data = dict(
        events=set(ix.events), s_effects=set(ix.s_effects), s_triggers=set(ix.s_triggers),
        ideas=set(ix.ideas), decisions=set(ix.decisions), sprites=set(ix.sprites), loc=dict(ix.loc),
        loc_vanilla=ix.loc_vanilla, known_keys=ix.known_keys, tags=tags, opinion=opinion, dynmods=dynmods,
        modtokens=modtokens, buildings=buildings, techs=techs, chars=chars, tree_ids=tree_ids,
        focus_files=dict(focus_files), stubs=stubs, focus_refs=focus_refs, idea_tokens=ix.idea_tokens,
        sloc=ix.sloc,
    )
    with open(CACHE, "wb") as f:
        pickle.dump(data, f)
    print(f"cache written: {CACHE} ({len(data['events'])} events, {len(data['focus_files'])} focuses)")


# ----------------------------------------------------------------- helpers
def relmod(p: Path) -> str:
    return p.resolve().relative_to(MOD.resolve()).as_posix()


def git_head_bytes(r: str):
    try:
        return subprocess.run(["git", "-C", str(REPO), "show", f"HEAD:Cold War Iron Curtain/{r}"],
                              capture_output=True, check=True).stdout
    except subprocess.CalledProcessError:
        return None


class Lint:
    def __init__(self, cache):
        self.c = cache
        self.out = []          # (level, file, line, code, msg)
        self.counts = {}

    def F(self, f, l, code, msg):
        self.out.append(("FAIL", f, l, code, msg))

    def W(self, f, l, code, msg):
        self.out.append(("WARN", f, l, code, msg))

    # ------------------------------------------------------------- generic script checks
    def script_checks(self, r, root, defs):
        c = self.c
        known_yes = c["known_keys"] | c["s_effects"] | c["s_triggers"] | defs["s_effects"] | defs["s_triggers"]
        for nd in root.iter():
            k, v = nd.key, nd.value
            if k is None:
                continue
            par = nd.parent.key if nd.parent is not None else None
            # flat money / influence / removed identifiers
            if k in MONEY:
                self.F(r, nd.line, "money", f"flat-money call `{k}`")
            if k in ("set_variable", "add_to_variable", "subtract_from_variable", "check_variable") and nd.children:
                for cc in nd.children:
                    if cc.key in MONEY_VARS:
                        self.F(r, nd.line, "money", f"`{k}` on `{cc.key}`")
                    if cc.key in SPHERE_VARS and k != "check_variable":
                        self.F(r, nd.line, "sphere", f"hand-written sphere variable `{cc.key}`")
            if INFLUENCE_RE.search(k) or (v and INFLUENCE_RE.search(v)):
                self.F(r, nd.line, "influence", f"influence remnant `{k}`")
            if REMOVED_RE.match(k) or (v and REMOVED_RE.match(v)):
                self.F(r, nd.line, "removed", f"removed identifier `{k if REMOVED_RE.match(k) else v}`")
            if k in OLD_SOCIAL_STEPS:
                self.F(r, nd.line, "oldstep", f"old social-law step `{k}`; use policy_target_temp + swap_*_ideas")
            if k == "cwic_take_loan" and v == "yes" and nd.parent is not None and not r.startswith("common/scripted_effects/"):
                tv = {}
                for sib in nd.parent.children:
                    if sib is nd:
                        break
                    if sib.key == "set_temp_variable" and sib.children:
                        for cc in sib.children:
                            if cc.key:
                                tv[cc.key] = cc.value
                if tv.get("lender_temp") in ("1", "2") and tv.get("loan_no_payout_temp") != "1":
                    self.F(r, nd.line, "money", "domestic cwic_take_loan pays the amount out as cash (set loan_no_payout_temp = 1 or use a spending/development step)")
            if k == "set_state_category":
                self.F(r, nd.line, "statecat", "hand-set state category")
            if k == "add_ai_strategy" and nd.children and nd.scalar("type") == "send_volunteers_desire":
                self.F(r, nd.line, "volunteer", "send_volunteers_desire strategy injection")
            if k == "has_building":
                self.F(r, nd.line, "has_building", "`has_building` trigger; use check_variable = { building_level@X > 0 }")
            if k == "free_building_slots" and nd.children and nd.scalar("building") in PROVINCE_BUILDINGS:
                self.F(r, nd.line, "slots", f"free_building_slots on province building `{nd.scalar('building')}`")
            if k in ("for_each_scope_loop", "for_each_loop") and nd.children:
                if nd.get("limit") is not None:
                    self.F(r, nd.line, "loop_limit", f"`limit` directly inside `{k}`")
            if (v and "$" in v) or "$" in k:
                if r.startswith("common/scripted_effects/") or r.startswith("common/scripted_triggers/"):
                    self.F(r, nd.line, "param", "`$PARAM$` in scripted effect/trigger")
            # yes-calls
            if k.startswith("GFX_"):
                if k not in c["sprites"] and k not in defs["sprites"]:
                    self.F(r, nd.line, "sprite", f"undefined sprite `{k}`")
                continue
            if par in ("rule", "rules", "modifier", "targeted_modifier", "equipment_bonus", "research_bonus", "allowed_civil_war", "ai_strategy"):
                pass
            elif v in ("yes", "no") and k not in known_yes and not is_dynamic(k) and not TAG_RE.match(k):
                self.F(r, nd.line, "undef_call", f"`{k} = {v}` is not a known effect/trigger or scripted effect/trigger")
            if v == "yes" and k in c["stubs"]:
                self.F(r, nd.line, "stub", f"call to stub `{k}`")
            # scripted effect called with a parameter block
            if nd.children is not None and nd.parent is not root and (k in c["s_effects"] or k in defs["s_effects"]) and k not in c["known_keys"]:
                if nd.children:
                    self.F(r, nd.line, "param", f"scripted effect `{k}` called with a parameter block")
            # tags
            if TAG_RE.match(k) and nd.children is not None and k not in c["tags"] and k not in NOT_TAGS and not k.isdigit():
                self.F(r, nd.line, "tag", f"scope `{k}` is not a defined country tag")
            if k in TAG_KEYS and v and TAG_RE.match(v) and v not in c["tags"] and v not in NOT_TAGS:
                self.F(r, nd.line, "tag", f"`{k} = {v}`: `{v}` is not a defined country tag")
            if v and re.match(r"^[A-Z][A-Z0-9]{2}\.id$", v) and v[:3] not in c["tags"]:
                self.F(r, nd.line, "tag", f"`{v}`: not a defined country tag")
            # references
            if k in ("country_event", "news_event", "state_event", "unit_leader_event") and not (r.startswith("events/") and nd.parent is root):
                eid = v if v and v not in ("yes", "no") else (nd.scalar("id") if nd.children else None)
                if eid and not is_dynamic(eid) and eid not in c["events"] and eid not in defs["events"]:
                    self.F(r, nd.line, "event", f"undefined event `{eid}`")
            ideas_used = []
            if k in ("add_ideas", "remove_ideas", "has_idea"):
                if v and v not in ("yes", "no"):
                    ideas_used.append(v)
                elif nd.children:
                    ideas_used += [cc.value for cc in nd.children if cc.key is None and cc.value]
            if k in ("add_timed_idea", "modify_timed_idea") and nd.children:
                ideas_used.append(nd.scalar("idea"))
            if k == "swap_ideas" and nd.children:
                ideas_used += [nd.scalar("add_idea"), nd.scalar("remove_idea")]
            for i in ideas_used:
                if i and not is_dynamic(i) and i not in c["ideas"] and i not in defs["ideas"]:
                    self.F(r, nd.line, "idea", f"undefined idea `{i}`")
            if k in ("add_opinion_modifier", "remove_opinion_modifier", "has_opinion_modifier", "reverse_add_opinion_modifier") and nd.children:
                m = nd.scalar("modifier")
                if m and m not in c["opinion"] and m not in defs["opinion"]:
                    self.F(r, nd.line, "opinion", f"undefined opinion modifier `{m}`")
            if k in ("add_dynamic_modifier", "remove_dynamic_modifier", "has_dynamic_modifier") and nd.children:
                m = nd.scalar("modifier")
                if m and not is_dynamic(m) and m not in c["dynmods"] and m not in defs["dynmods"]:
                    self.F(r, nd.line, "dynmod", f"undefined dynamic modifier `{m}`")
            if k in ("activate_decision", "unlock_decision_tooltip", "activate_mission", "remove_decision", "has_decision"):
                d = v if v and v not in ("yes", "no") else (nd.scalar("decision") if nd.children else None)
                if d and not is_dynamic(d) and d not in c["decisions"] and d not in defs["decisions"]:
                    self.F(r, nd.line, "decision", f"undefined decision `{d}`")
            if k in ("load_focus_tree", "has_focus_tree"):
                t = v if v else (nd.scalar("tree") if nd.children else None)
                if t and t not in c["tree_ids"] and t not in defs["tree_ids"]:
                    self.F(r, nd.line, "tree", f"undefined focus tree `{t}`")
            if k in ("add_building_construction", "free_building_slots") and nd.children:
                b = nd.scalar("type") or nd.scalar("building")
                if b and b not in c["buildings"] and not is_dynamic(b):
                    self.F(r, nd.line, "building", f"undefined building `{b}`")
            if k in ("recruit_character", "retire_character", "promote_character", "has_character") and v and v not in ("yes", "no"):
                if not is_dynamic(v) and v not in c["chars"] and v not in defs["chars"]:
                    self.F(r, nd.line, "character", f"undefined character `{v}`")
            if k in ("has_tech", "set_technology") and v and v not in c["techs"] and not is_dynamic(v):
                self.F(r, nd.line, "tech", f"undefined technology `{v}`")
            if v and v.startswith("GFX_") and v not in c["sprites"] and v not in defs["sprites"] and not is_dynamic(v):
                self.F(r, nd.line, "sprite", f"undefined sprite `{v}`")
            # modifier tokens in ideas / dynamic modifiers
            if k in ("modifier",) and nd.children and (r.startswith("common/ideas/") or r.startswith("common/dynamic_modifiers/")):
                for cc in nd.children:
                    bm = re.match(r"^(?:state_)?(?:production_speed|repair_speed)_(\w+)_factor$", cc.key or "")
                    if bm and bm.group(1) in c["buildings"]:
                        continue
                    if cc.key and re.match(r"^(\w+_(drift|acceptance|drift_from_guarantees)|(country|state|temporary_state)_resource_\w+|production_cost_\w+_factor|license_\w+)$", cc.key):
                        continue
                    if cc.key and cc.children is None and cc.key not in c["modtokens"] and cc.key not in defs["modtokens"] \
                            and cc.key not in c["known_keys"] and not is_dynamic(cc.key) and cc.key not in ("custom_modifier_tooltip",):
                        self.F(r, cc.line, "modifier", f"unknown modifier token `{cc.key}`")
            # on_actions: global on_monthly with tag check
            if r.startswith("common/on_actions/") and k in ("on_monthly", "on_weekly", "on_daily") and nd.children:
                for e in nd.getall("effect"):
                    for sub in e.iter():
                        if sub.key == "tag" and sub.value and TAG_RE.match(sub.value):
                            self.F(r, sub.line, "on_action", f"global `{k}` checks `tag = {sub.value}`; use `{k}_{sub.value}`")
                            break

    # ------------------------------------------------------------- focus checks
    def focus_checks(self, r, root, defs, all_loc):
        c = self.c
        for tree in root.getall("focus_tree") or [root]:
            pass
        focus_nodes = [nd for nd in root.iter() if nd.key in ("focus", "shared_focus") and nd.children is not None and nd.scalar("id")]
        seen_order = {}
        for i, nd in enumerate(focus_nodes):
            seen_order.setdefault(nd.scalar("id"), i)
        local_ids = set(seen_order)
        all_ids = set(c["focus_files"]) | local_ids
        positions = defaultdict(list)
        stats = dict(focuses=len(focus_nodes), empty_rewards=0, missing_loc=0, money=0, influence=0, forks=0,
                     forks_ai=0, cost_days=0.0)
        point_days = 5.0
        try:
            m = re.search(r"FOCUS_POINT_DAYS\s*=\s*([\d.]+)", read_text(MOD / "common/defines/IC_Defines.lua"))
            point_days = float(m.group(1)) if m else 5.0
        except OSError:
            pass
        for i, nd in enumerate(focus_nodes):
            fid = nd.scalar("id")
            files = [f for f in c["focus_files"].get(fid, []) if f != r]
            if files:
                self.F(r, nd.line, "dup_focus", f"focus id `{fid}` also defined in {files[0]}")
            for blk in ("prerequisite", "mutually_exclusive"):
                for b in nd.getall(blk):
                    for cc in b.children or []:
                        if cc.key == "focus" and cc.value and cc.value not in all_ids:
                            self.F(r, cc.line, "ref", f"{blk} -> missing focus `{cc.value}`")
            rp = nd.scalar("relative_position_id")
            if rp:
                if rp not in all_ids:
                    self.F(r, nd.line, "ref", f"relative_position_id -> missing focus `{rp}`")
                elif rp in local_ids and seen_order[rp] >= i:
                    self.F(r, nd.line, "relpos_order", f"relative_position_id `{rp}` is defined later in the file")
            rewards = nd.getall("completion_reward")
            if not rewards or all(not (b.children) for b in rewards):
                self.F(r, nd.line, "empty_reward", f"`{fid}` has no or empty completion_reward")
                stats["empty_rewards"] += 1
            elif len(rewards) > 1:
                self.W(r, nd.line, "multi_reward", f"`{fid}` has {len(rewards)} completion_reward blocks")
            for key in (fid, fid + "_desc"):
                if key not in all_loc and key not in c["loc_vanilla"]:
                    self.F(r, nd.line, "loc", f"missing loc key `{key}`")
                    stats["missing_loc"] += 1
            icon = nd.scalar("icon")
            if icon and icon not in c["sprites"] and icon not in defs["sprites"] and not is_dynamic(icon):
                self.F(r, nd.line, "icon", f"undefined icon `{icon}`")
            if nd.get("mutually_exclusive") is not None:
                stats["forks"] += 1
                if nd.get("ai_will_do") is not None:
                    stats["forks_ai"] += 1
                else:
                    self.W(r, nd.line, "ai", f"fork `{fid}` has no ai_will_do")
            x, y = nd.scalar("x"), nd.scalar("y")
            positions[(rp, x, y)].append(fid)
            try:
                stats["cost_days"] += float(nd.scalar("cost") or 10) * point_days
            except ValueError:
                pass
            av = nd.get("available")
            if av is not None:
                for cc in av.children or []:
                    if cc.key in ("has_country_flag", "has_global_flag", "check_variable"):
                        self.W(r, cc.line, "bare_check", f"`{fid}` available has bare `{cc.key}` without custom_trigger_tooltip")
        for key, ids in positions.items():
            if len(ids) > 1 and key[1] is not None:
                self.W(r, 0, "overlap", f"focuses share position {key}: {', '.join(ids)}")
        txt = read_text(MOD / r)
        stats["money"] = sum(txt.count(m) for m in MONEY)
        stats["influence"] = len(INFLUENCE_RE.findall(txt))
        self.counts[r] = stats

    # ------------------------------------------------------------- loc
    def loc_checks(self, r):
        p = MOD / r
        b = p.read_bytes()
        if not b.startswith(b"\xef\xbb\xbf"):
            self.F(r, 1, "loc_bom", "loc file missing UTF-8 BOM")
        text = b.decode("utf-8-sig", "replace")
        first = next((ln for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#")), "")
        if first.strip() != "l_english:":
            self.F(r, 1, "loc_header", "first line is not `l_english:`")
        seen = {}
        for ln, line in enumerate(text.splitlines(), 1):
            m = re.match(r'^\s*([^\s:#"]+):\d*\s*"', line)
            if not m:
                continue
            k = m.group(1)
            if k in seen:
                self.F(r, ln, "loc_dup", f"duplicate key `{k}` (also line {seen[k]})")
            seen[k] = ln
            other = self.c["loc"].get(k)
            if other and other != r:
                self.F(r, ln, "loc_dup", f"key `{k}` also defined in {other}")

    # ------------------------------------------------------------- removed focus ids still referenced
    def removed_focus_checks(self, r, root):
        head = git_head_bytes(r)
        if head is None:
            return
        old_root, _ = parse(head.decode("utf-8-sig", "replace"))
        old = {nd.scalar("id") for nd in old_root.iter() if nd.key in ("focus", "shared_focus") and nd.children is not None}
        new = {nd.scalar("id") for nd in root.iter() if nd.key in ("focus", "shared_focus") and nd.children is not None}
        gone = {i for i in old - new if i} - set(self.c["focus_files"]).difference(old)
        for v, rr, l, k in self.c["focus_refs"]:
            if v in gone:
                self.F(rr, l, "removed_focus", f"`{k}` references focus `{v}` removed from {r}")

    def encoding_check(self, r):
        head = git_head_bytes(r)
        if head is None:
            return
        now = (MOD / r).read_bytes()
        if head.startswith(b"\xef\xbb\xbf") != now.startswith(b"\xef\xbb\xbf"):
            self.F(r, 1, "bom", "BOM added or removed")
        try:
            head.decode("utf-8")
            try:
                now.decode("utf-8")
            except UnicodeDecodeError:
                self.F(r, 1, "encoding", "file was UTF-8 and is no longer")
        except UnicodeDecodeError:
            pass


def local_defs(paths):
    d = defaultdict(set)
    for r in paths:
        if not r.endswith(".txt"):
            continue
        root, _ = parse(read_text(MOD / r))
        if r.startswith("events/"):
            for c in root.children:
                if c.key and c.key.endswith("_event") and c.children is not None and c.scalar("id"):
                    d["events"].add(c.scalar("id"))
        elif r.startswith("common/scripted_effects/"):
            d["s_effects"] |= {c.key for c in root.children if c.key}
        elif r.startswith("common/scripted_triggers/"):
            d["s_triggers"] |= {c.key for c in root.children if c.key}
        elif r.startswith("common/ideas/"):
            for ideas in root.getall("ideas"):
                for cat in ideas.children or []:
                    for idea in cat.children or []:
                        if idea.key and idea.children is not None:
                            d["ideas"].add(idea.key)
        elif r.startswith("common/decisions/"):
            for cat in root.children:
                for dd in cat.children or []:
                    if dd.key and dd.children is not None:
                        d["decisions"].add(dd.key)
        elif r.startswith("common/opinion_modifiers/"):
            for c in root.children:
                if c.key == "opinion_modifiers":
                    d["opinion"] |= {cc.key for cc in c.children or [] if cc.key}
                elif c.key:
                    d["opinion"].add(c.key)
        elif r.startswith("common/dynamic_modifiers/"):
            d["dynmods"] |= {c.key for c in root.children if c.key}
        elif r.startswith("common/modifier_definitions/"):
            d["modtokens"] |= {c.key for c in root.children if c.key}
        elif r.startswith("common/characters/"):
            c0 = root.get("characters")
            d["chars"] |= {c.key for c in (c0.children if c0 else []) if c.key}
        elif r.startswith("common/national_focus/"):
            d["tree_ids"] |= {t.scalar("id") for t in root.getall("focus_tree") if t.scalar("id")}
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--build-cache", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()
    if a.build_cache:
        build_cache()
        if not a.files:
            return 0
    if not CACHE.exists():
        print("no cache: run with --build-cache first", file=sys.stderr)
        return 2
    with open(CACHE, "rb") as f:
        cache = pickle.load(f)
    paths = []
    for f in a.files:
        p = Path(f)
        if not p.is_absolute():
            p = (MOD / f) if (MOD / f).exists() else (Path.cwd() / f)
        paths.append(relmod(p))
    defs = local_defs(paths)
    all_loc = set(cache["loc"])
    for r in paths:
        if r.endswith(".yml"):
            for m in re.finditer(r'^\s*([^\s:#"]+):\d*\s*"', read_text(MOD / r), re.M):
                all_loc.add(m.group(1))
    L = Lint(cache)
    for r in paths:
        if r.endswith(".yml"):
            L.loc_checks(r)
            continue
        text = read_text(MOD / r)
        root, errs = parse(text)
        for l, m in errs:
            L.F(r, l, "braces", m)
        L.encoding_check(r)
        L.script_checks(r, root, defs)
        if r.startswith("common/national_focus/"):
            L.focus_checks(r, root, defs, all_loc)
            L.removed_focus_checks(r, root)
    fails = [o for o in L.out if o[0] == "FAIL"]
    for lvl, f, l, code, msg in sorted(set(L.out), key=lambda o: (o[0] != "FAIL", o[1], o[2])):
        print(f"{lvl} {f}:{l} [{code}] {msg}")
    print("\nCOUNTS")
    for r, s in L.counts.items():
        print(f"  {r}: " + ", ".join(f"{k}={round(v) if isinstance(v, float) else v}" for k, v in s.items()))
    print(f"\n{len(fails)} FAIL, {len(L.out) - len(fails)} WARN")
    if a.json:
        Path(a.json).write_text(json.dumps(dict(results=L.out, counts=L.counts), indent=1), "utf-8")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
