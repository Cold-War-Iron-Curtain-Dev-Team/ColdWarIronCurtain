"""Read a text HOI4 save and compare its world state with the historical campaign record."""
import argparse
import csv
import datetime
import re
import unicodedata
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent

def read_save(path):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            raw = archive.read("gamestate")
    else:
        raw = path.read_bytes()
    if not raw.startswith(b"HOI4txt"):
        raise ValueError("A text save is required. Launch the test with -force_text_save.")
    return raw.replace(b"\r\n", b"\n")

def section(text, key):
    start = re.search(rb"(?m)^" + key + rb"=\{\n", text)
    if not start:
        return b""
    # Some wrapped arrays emit unindented tokens inside a top-level section.
    # The game writes these three large dictionaries in a fixed sequence.
    if key == b"countries":
        # A country may contain unindented arrays. The closing dictionary is
        # followed by the next named top-level field, typically a faction.
        stop = re.compile(rb"^\}\n(?=[a-z_]+=)", re.M).search(text, start.end())
        return text[start.end():stop.start()] if stop else text[start.end():]
    if key == b"character_manager":
        stop = text.find(b"\ncountries={", start.end())
        if stop >= 0:
            return text[start.end():stop]
    end = re.search(rb"(?m)^\w+=", text[start.end():])
    return text[start.end(): start.end() + end.start()] if end else text[start.end():]

def entries(data, pattern):
    hits = list(re.finditer(pattern, data, re.M))
    for i, m in enumerate(hits):
        end = hits[i+1].start() if i+1 < len(hits) else len(data)
        yield m, data[m.end():end]

def field(text, pattern):
    result = re.search(pattern, text, re.M)
    return result[1].decode("utf-8", "replace") if result else ""

def normalized(s):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())

def parse_save(path):
    data = read_save(path)
    day = field(data, rb'^date="(\d+\.\d+\.\d+)\.\d+"')
    date = datetime.date(*map(int, day.split(".")))
    chars = {}
    for _, record in entries(section(data, b"character_manager"), rb"^\t\tcharacter=\{\n"):
        ident = field(record, rb"^\t\t\tid=\{ id=(\d+) type=73")
        name = field(record, rb'^\t\t\tname="([^"]+)"')
        if ident and name:
            chars[ident] = name
    countries = {}
    for match, record in entries(section(data, b"countries"), rb"^\t([A-Z0-9]{3})=\{\n(?=\t\tinstances_counter=)"):
        tag = match[1].decode()
        party = field(record, rb"^\t\t\truling_party=(\w+)")
        party_start = re.search(rb"^\t\t\t\t"+party.encode()+rb"=\{\n", record, re.M) if party else None
        char = ""
        if party_start:
            party_section = record[party_start.end():].split(b"\n\t\t\t\t}\n", 1)[0]
            char = field(party_section, rb"character=\{ id=(\d+) type=73")
        countries[tag] = {"leader":chars.get(char,""), "party":party,
                          "tree":field(record, rb'^\t\tfocus_tree="([^"]+)"'), "record":record}
    states = {}
    for match, record in entries(section(data, b"states"), rb"^\t(\d+)=\{\n"):
        owner = field(record, rb'^\t\towner="([A-Z0-9]{3})"')
        controller = field(record, rb'^\t\tcontroller="([A-Z0-9]{3})"')
        if owner:
            states[int(match[1])] = (owner, controller or owner)
    return date, countries, states

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("save", type=Path)
    parser.add_argument("--report", type=Path, required=True, help="Output CSV of mismatches, matches and gaps")
    args = parser.parse_args()
    day, countries, states = parse_save(args.save)
    date_text = day.isoformat()
    active = {owner for owner, controller in states.values()}
    results = []
    with (HERE/"leadership.csv").open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            if not row["from"] <= date_text <= row["until"]:
                continue
            tag = row["tag"]
            name = countries.get(tag, {}).get("leader", "")
            expected = row["cwic_name_or_reference"]
            reference = normalized(row["effective_ruler"])
            observed = normalized(name)
            status = "match" if observed and (observed == normalized(expected) or reference and reference in observed) else "review"
            if tag not in active:
                status = "absent"
            results.append((date_text,tag,"leadership reference",expected,name,status))
    with (HERE/"checkpoints.csv").open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            if not row["from"] <= date_text <= row["through"]:
                continue
            tag, kind, key = row["tag"], row["kind"], row["key"]
            if kind == "leader":
                actual = countries.get(tag,{}).get("leader","") if tag in active else ""
            elif kind == "exists":
                actual = "yes" if tag in active else "no"
            elif kind == "owner":
                actual = states.get(int(key),("",""))[0]
            elif kind == "controller":
                actual = states.get(int(key),("",""))[1]
            elif kind == "tree":
                actual = countries.get(tag,{}).get("tree","")
            elif kind == "country_flag":
                record = countries.get(tag,{}).get("record",b"")
                actual = "yes" if re.search(rb"(?m)^\t\t\t"+re.escape(key.encode())+rb"=\{",record) else "no"
            else:
                raise ValueError("Unknown checkpoint kind "+kind)
            ok = any(normalized(alt)==normalized(actual) for alt in row["expected"].split("|"))
            results.append((date_text,tag,row["milestone"],row["expected"],actual,"pass" if ok else "FAIL"))
    args.report.parent.mkdir(exist_ok=True, parents=True)
    with args.report.open("w",encoding="utf-8",newline="") as stream:
        w = csv.writer(stream)
        w.writerow(("date","tag","check","expected","observed","result"))
        w.writerows(results)
    from collections import Counter
    print(date_text, "state owners", len(active), "states", len(states), "results", dict(Counter(r[-1] for r in results)))
    return int(any(r[-1]=="FAIL" for r in results))

if __name__ == "__main__":
    raise SystemExit(main())

