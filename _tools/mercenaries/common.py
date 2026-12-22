"""Small helpers for the repetitive Clausewitz tables. Handwritten lifecycle lives in the mod."""
from pathlib import Path
from textwrap import indent
import sys

MOD = Path(__file__).resolve().parents[2] / "Cold War Iron Curtain"
LOC = {}
SELECTORS = []
DIFF = []
def write(path, text, bom=False):
    path = MOD / path
    data = (text.strip() + "\n").encode("utf-8-sig" if bom else "utf-8")
    if "--check" in sys.argv:
        if not path.exists() or path.read_bytes().replace(b"\r\n", b"\n") != data:
            DIFF.append(str(path))
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

def loc(key, value):
    assert key not in LOC or value == LOC[key], key
    LOC[key] = value
    return key

def join(*parts):
    return "\n".join(s for s in parts if s)

def block(name, *body):
    return name + " = {\n" + indent(join(*body), "\t") + "\n}"

def effect(key, *body):
    return block("cwic_merc_" + key, *body)

def call(key):
    return "cwic_merc_" + key + " = yes"

def check(test):
    return "check_variable = { " + test + " }"

def cond(test, *body, alt=False):
    return block("else_if" if alt else "if", "limit = { " + test + " }", *body)

def switch(var, rows):
    return join(*(cond(check(f"{var} = {i}"), value, alt=i != next(iter(rows))) for i, value in rows.items()))

def op(action, v, val):
    return action + " = { " + v + " = " + str(val) + " }"

def put(v, val):
    return op("set_variable", v, val)

def add(v, val):
    return op("add_to_variable", v, val)

def push(v, val):
    return op("add_to_array", v, val)

def tmp(v, val):
    return op("set_temp_variable", v, val)

def seq(table):
    return enumerate(table, 1)

def selector(name, options, default="-"):
    key = "CM_" + name
    lines = []
    for i, (test, phrase) in enumerate(options):
        value = loc(f"{key}_{i}", phrase)
        lines.append("text = { trigger = { " + test + " } localization_key = " + value + " }")
    lines.append("text = { localization_key = " + loc(key+"_other", default) + " }")
    SELECTORS.append(block("defined_text", "name = " + key, *lines))
    return "[" + key + "]"

def doc(text):
    """A paper as typed: one source line is one line on the page, an empty line a gap."""
    return "\\n".join(line.rstrip() for line in text.strip("\n").split("\n"))

def choices(name, var, table, default="-", start=1):
    return selector(name, [(check(f"{var} = {i}"), phrase) for i, phrase in enumerate(table, start)], default)
