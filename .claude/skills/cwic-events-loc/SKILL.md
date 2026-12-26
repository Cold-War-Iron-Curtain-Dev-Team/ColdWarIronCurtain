---
name: cwic-events-loc
description: Write or fix CWIC events, decisions, news and English localisation, including tooltips and missing text.
argument-hint: "[event, decision or text change]"
---

# CWIC events, decisions and text

Requested change: $ARGUMENTS

If the request and conversation leave the intended change unclear, ask before editing.

Paths below are inside `Cold War Iron Curtain/`. Sections 3 to 6 of `Focus_Tree_Rework_Swarm_Prompt.md` hold the full rules and the list of usable scripted effects.

## Pick the right tool

| Situation | Use |
|---|---|
| Only this country can commit to it, and it closes other options | Focus |
| Either side could start it, or it repeats | Decision |
| It follows from a commitment, or happens regardless | Country event chain |
| It changes the world for the receiver | News event |

A popup must offer a choice, change something, or warn of something coming. Otherwise cut it.

## Before writing

1. Read the country's existing events, decisions and flags. Extend its files and namespace instead of starting new ones. Indochina and Burma have fixed owner files, listed in section 3.
2. Grep for the historical event you have in mind. It may already exist under another tag.
3. Copy the style of a neighbouring event. `events/PRC_post_mao.txt` is a recent example.
4. For dates, people or disputed claims, get sources first. The `cwic-history-researcher` agent can do this.

## Events

- Declare `add_namespace` once. Check the id is unused across `events/`.
- Give each event a title, a description, a defined picture, at least one visible effect and a caller.
- Use `is_triggered_only = yes` unless the event really needs to poll. Give a polled event a tight trigger and a stop condition.
- Diplomacy has two ends. The receiver can refuse, both sides learn the result, and refusal does not strand the chain.
- Check that the other country exists, and that the deal still makes sense when the reply arrives.
- Add `ai_chance` where options differ, respecting `is_historical_focus_on`.
- Explain hidden effects that matter with `custom_effect_tooltip`, and unclear conditions with `custom_trigger_tooltip`.
- `major = yes` belongs on news events only, and each one needs a row in `_tools/news_tiers/news_tiers.csv` at the repository root. Pick the narrowest honest tier: `local`, `regional` or `world`.
- Periodic country logic goes in tag-specific on_actions such as `on_monthly_TAG`, not global `on_monthly` with a tag check.

## Engine and repository traps

- Scripted effects take no arguments. Set temp variables, then call `effect_name = yes`.
- `FROM`, `ROOT` and `PREV` change with nesting. Trace each one from the caller.
- `limit` does not work directly inside `for_each_scope_loop`. Put an `if` inside it.
- `check_variable` has no `>=`.
- `has_focus_tree` takes the tree id, not the filename.
- Flags are case-sensitive. So are filenames on Linux, even though Windows hides it.
- `NOR` is Norway. Thailand is `SIA`. Check tags in `common/country_tags/`.
- For building levels use `check_variable = { building_level@X > 0 }`, not `has_building`.
- Province buildings (`bunker`, `coastal_bunker`, `naval_base`) do not use `free_building_slots`.
- Do not use flat cash, removed influence effects, or hand-set `Sphere_Leader`. Section 5 gives the replacements.
- If you are unsure an effect or trigger exists, grep vanilla script and the game's `documentation/` folder. Real vanilla usage beats the docs.

## English text

- Files are `localisation/english/*_l_english.yml`: UTF-8 **with BOM**, first line `l_english:`. Prefer the tag's existing file, such as `PRC_events_l_english.yml`.
- Many tools drop the BOM. After writing, check that the first three bytes are `ef bb bf` (`head -c 3 <file> | xxd`).
- Before adding a key, grep that it does not exist. Duplicate keys conflict silently.
- Keep `$KEY$`, `[Scope.Function]`, `§Y...§!` and `£icon` codes intact and closed.
- Write descriptions in two to four plain sentences in the voice of the period. Say what is at stake. Do not repeat the effects shown in the tooltip.
- An option is what the government says or decides, not "OK".
- Write what a contemporary could know on that date. Do not present rumour or a contested claim as fact, and do not invent quotations from real people.
- Edit English only, unless asked for another language.

## Finish

Lint touched files with `_tools/focus_rework/focus_lint.py`, which checks event ids, calls and text keys. If you touched news, run the news-tier check. `cwic-validate` lists the rest. Then report the chain as caller, events, options and endings, so a reader can see that every path ends.
