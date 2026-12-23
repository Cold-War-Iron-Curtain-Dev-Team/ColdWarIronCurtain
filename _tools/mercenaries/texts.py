"""The papers: every event of Private Military Affairs as a document of its country and date.

A text is kept by event, family and period. The families are those of catalogue.FAMILIES plus
"gen" (everyone else); the periods are catalogue.PERIODS. A version is named "us_b" (family and
period), "us" (that family at any date), "gen_b" or "gen". The game shows the most particular
one that exists; "gen" must exist, so no country ever reads an empty page.

The standard, with the sample the lead approved on 2026-12-22 and the sources for each form, is
in _tools/mercenaries/README.md (section "Writing").
"""
import urllib.parse

from catalogue import *
from common import *
from tables import day, dated

CELLS = [(family, period) for family in (*FAMILIES, "gen") for period in PERIODS]
# Event number -> {"t": title, "d": text, "o": {option number: label}, "sources": [lines]}.
# A title, text or label is one string, or a table of versions.
DOCS = {}


# The game prints its date with the hour and has no word for the day of the month alone
# (seen in the game, 2026-12-22). cwic_merc_today works the day out; every paper's event runs it.
DATE = "[?global.cm_dd|0] [GetMonth] [GetYear]"


# The game names the kinds of work in American spelling (Emergency Defense). Only an American paper
# prints the name so: the others are written in British spelling and take the _gb reading.
GB_NAMES = {"job": "cm_job", "logjob": "cm_log_job^cm_log", "brief": "cm_brief"}
for _name, _var in GB_NAMES.items():
    selector(_name + "_gb", [(check(f"{_var} = 11"), "Emergency Defence")], f"[CM_{_name}]")


def spelt(name, body):
    """The body of a paper with the names of the kinds of work in its family's spelling."""
    if name.split("_")[0] != "us":
        for token in GB_NAMES:
            body = body.replace(f"[CM_{token}]", f"[CM_{token}_gb]")
    return body


def paper(n, title, text, options=None, sources=()):
    assert n not in DOCS, n
    if not isinstance(text, str):
        text = {name: spelt(name, body).replace("[DATE]", DATE) for name, body in text.items()}
    else:
        text = spelt("gen", text).replace("[DATE]", DATE)
    DOCS[n] = {"t": title, "d": text, "o": options or {}, "sources": list(sources)}


def resolve(table, family, period):
    """The name of the version a country of this family reads in this period."""
    for name in (f"{family}_{period}", family, f"gen_{period}", "gen"):
        if name in table:
            return name
    raise KeyError("no general version")


def cover(table):
    """Version -> the cells it serves. Every cell is served by exactly one version."""
    served = {}
    for family, period in CELLS:
        served.setdefault(resolve(table, family, period), []).append((family, period))
    assert set(served) == set(table), ("a version no country can read", sorted(set(table) - set(served)))
    return served


def condition(cells):
    """The cells as one trigger. The versions of a text never overlap, so their order in the file
    does not matter to the game."""
    by_family = {}
    for family, period in cells:
        by_family.setdefault(family, []).append(period)
    parts = []
    for family, periods in by_family.items():
        who = call("fam_" + family)
        when = [call("era_" + period) for period in periods]
        if len(periods) == len(PERIODS):
            parts.append([who])
        elif len(when) == 1:
            parts.append([who, when[0]])
        else:
            parts.append([who, "OR = { " + " ".join(when) + " }"])
    if len(parts) == 1:
        return " ".join(parts[0])
    return "OR = { " + " ".join(p[0] if len(p) == 1 else "AND = { " + " ".join(p) + " }" for p in parts) + " }"


def versions(field, key, value):
    """The lines of an event's title or text: one plain line, or one block for each version."""
    if isinstance(value, str):
        return [f"{field} = " + loc(key, value)]
    served = cover(value)
    if len(served) == 1:
        return [f"{field} = " + loc(key, value["gen"])]
    lines = []
    for name in sorted(served, key=lambda v: (v == "gen", len(served[v]), v)):
        text_key = loc(key if name == "gen" else f"{key}_{name}", value[name])
        lines.append(block(field, "text = " + text_key, "trigger = { " + condition(served[name]) + " }"))
    return lines


def by_family(name, table):
    """A short text that differs by family only (an option, a decision's description): the text
    itself when there is one version, otherwise a scripted text that picks by family."""
    if isinstance(table, str):
        return table
    assert "gen" in table and all(k in FAMILIES or k == "gen" for k in table), name
    if len(table) == 1:
        return table["gen"]
    return selector(name, [(call("fam_" + family), text) for family, text in table.items() if family != "gen"],
                    table["gen"])


def head(n, key, title, text):
    """Title and text lines of event n: its paper if it has one, otherwise the texts passed."""
    held = DOCS.get(n)
    if held:
        title, text = held["t"], held["d"]
    return versions("title", key + ".t", title) + versions("desc", key + ".d", text)


def option(n, j, text):
    """The label of option j (from 1) of event n."""
    held = DOCS.get(n, {}).get("o", {})
    return by_family(f"o{n}_{j}", held[j]) if j in held else text


def day_line(n):
    """What the event of a paper does before it is read: the day of the month for its date line."""
    return "immediate = { hidden_effect = { cwic_merc_today = yes } }" if n in DOCS else ""


def sources(n):
    """The comment the bibliography reads, to stand directly above the event."""
    lines = DOCS.get(n, {}).get("sources")
    if not lines:
        return ""
    return join("# Sources:", *("#   " + line for line in lines))


def american(text):
    """A shared line in American spelling and words. Shared lines are written the British way."""
    for old, new in AMERICAN:
        text = text.replace(old, new).replace(old.capitalize(), new.capitalize())
    return text


AMERICAN = [("armoured", "armored"), ("defence", "defense"), ("programme", "program"), ("lorries", "trucks"),
            ("lorry", "truck"), ("petrol", "gasoline"), ("metres", "meters"), ("kilometres", "kilometers"),
            ("centre", "center"), ("organis", "organiz"), ("recognis", "recogniz"), ("authoris", "authoriz"),
            ("labour", "labor"), ("harbour", "harbor"), ("honour", "honor"), ("favour", "favor"),
            ("colour", "color"), ("calibre", "caliber"), ("manoeuvre", "maneuver"), ("aeroplane", "airplane"),
            ("aerodrome", "airfield"), ("tyres", "tires"), ("licence", "license"), ("cheque", "check"),
            ("signallers", "signalmen"), ("workshops", "shops"), ("stores", "supplies"), ("fortnight", "two weeks")]


def by_number(name, var, lines, default="-", start=1):
    """A shared line picked by a number (the kind of work, the result): American for the American
    family, as written for everyone else."""
    rows = [(call("fam_us") + " " + check(f"{var} = {i}"), american(line)) for i, line in enumerate(lines, start)
            if american(line) != line]
    rows += [(check(f"{var} = {i}"), line) for i, line in enumerate(lines, start)]
    return selector(name, rows, default)


def copied(new, old, swaps):
    """A copy of the scripted text CM_<old> that reads other variables. The texts are shared."""
    start = "defined_text = {\n\tname = CM_" + old + "\n"
    found = [s for s in SELECTORS if s.startswith(start)]
    assert len(found) == 1, old
    body = found[0][len(start):]
    for was, now in swaps:
        assert was in body, (old, was)
        body = body.replace(was, now)
    SELECTORS.append("defined_text = {\n\tname = CM_" + new + "\n" + body)


def people():
    """Names of staff as papers quote them. Run after words.words() has written CM_first and CM_last."""
    family_first = [i for i, (tag, *_rest) in seq(POOLS) if tag in FAMILY_FIRST]
    # The officer a closed contract was led by, kept in the record itself.
    log = [("cm_origin_id^cm_p", "cm_log_origin^cm_log")]
    copied("log_first", "first", log + [("cm_first^cm_p", "cm_log_first^cm_log")])
    copied("log_last", "last", log + [("cm_last^cm_p", "cm_log_last^cm_log")])
    selector("log_person", [("OR = { " + " ".join(check(f"cm_log_origin^cm_log = {i}") for i in family_first) + " }",
                             "[CM_log_last] [CM_log_first]")], "[CM_log_first] [CM_log_last]")
    # The member of staff who speaks for the rest (cwic_merc_d_spokesman).
    copied("doc_first", "first", [("^cm_p", "^cm_doc_p")])
    copied("doc_last", "last", [("^cm_p", "^cm_doc_p")])
    selector("doc_person", [("OR = { " + " ".join(check(f"cm_origin_id^cm_doc_p = {i}") for i in family_first) + " }",
                             "[CM_doc_last] [CM_doc_first]")], "[CM_doc_first] [CM_doc_last]")


# --- Offices and firms by date ----------------------------------------------------------------
# A paper names an office only while it bore that name.

SRC_OFFICES_US = [
    "US National Archives, Records of the Office of the Secretary of Defense (RG 330). "
    "https://www.archives.gov/research/guide-fed-records/groups/330.html Supports: the Assistant Secretary of "
    "Defense (International Security Affairs) and the General Counsel from 30 June 1953; the Comptroller from 1949",
    "FRUS 1977-80 vol. IV, list of persons. https://history.state.gov/historicaldocuments/frus1977-80v04/persons "
    "Supports: Stanley Resor as Under Secretary of Defense for Policy from 14 August 1978",
    "Department of Defense Key Officials 1947-2012, OSD Historical Office. "
    "https://web.archive.org/web/20130213203716/http://history.defense.gov/resources/DODKeyOfficials1947-2012.pdf "
    "Supports: the Assistant Secretary (Regional Security Affairs) from 6 July 1993 and the return to the old "
    "title on 11 April 1994",
    "Defense Intelligence Agency, 'The 1960's'. https://irp.fas.org/dia/product/present/dia-history_1960.html "
    "Supports: the Defense Attache System under the agency from 1 July 1965; before it each service kept its own attache",
]
SRC_OFFICES_UK = [
    "The National Archives (UK), catalogue C76, Ministry of Defence. https://beta.nationalarchives.gov.uk/catalogue/id/C76 "
    "Supports: the Ministry of 1947 and the unified Ministry under a Secretary of State from 1 April 1964",
    "The National Archives (UK), catalogue C5782, Defence Secretariat. "
    "https://beta.nationalarchives.gov.uk/catalogue/id/C5782 Supports: the Defence Secretariat, 1964 to 2 January 1985",
    "The Secretary of State for Foreign and Commonwealth Affairs Order 1968 (S.I. 1968 No. 1657). "
    "https://www.legislation.gov.uk/uksi/1968/1657/pdfs/uksi_19681657_en.pdf Supports: the Foreign and Commonwealth "
    "Office from 17 October 1968",
]
SRC_FORMS_US = [
    "1st Battalion (Mechanized), 5th Infantry, 25th Infantry Division, Combat After Action Report, June 1966 "
    "(Vietnam Helicopter Pilots Association). https://www.vhpa.org/KIA/panel/battle/66060310.HTM Supports: heading, "
    "numbered paragraphs, 'FOR THE COMMANDERS:' and the headings of an after action report",
    "FM 101-5, Staff Officers' Field Manual, 1968. https://archive.org/details/FM_101_5_S_O_P_1968 Supports: the five "
    "paragraphs of an order and 'Acknowledge'",
    "Disposition Form (DA Form 2496, 1 February 1962, replacing DD Form 96), used 1972, CIA reading room. "
    "https://archive.org/details/cia-readingroom-document-cia-rdp78-05927a000100150007-6 Supports: the form's fields "
    "and 'It is requested that'",
    "FRUS 1964-68 vol. XXIII, doc. 547. https://history.state.gov/historicaldocuments/frus1964-68v23/d547 Supports: "
    "the State Department telegram's numbered paragraphs and dropped articles",
    "CIA, Correspondence Manual, 1 April 1952. https://archive.org/details/CIA-RDP78-04718A000600100006-0 Supports: "
    "MEMORANDUM FOR, SUBJECT, numbered paragraphs, no salutation",
]
SRC_FORMS_US_A = [
    "AR 340-15, Correspondence, War Department, 1942 (National Library of Medicine). "
    "https://collections.nlm.nih.gov/ocr/nlm:nlmuid-101297016X80-leaf Supports: the military letter without salutation "
    "or close; 'Loss of company funds' as its sample subject",
]
SRC_FORMS_US_C = [
    "AR 25-50, Preparing and Managing Correspondence, 2001. https://archive.org/details/DTIC_ADA402203 Supports: "
    "MEMORANDUM FOR and the date forms of the late period",
]
SRC_FORMS_UK = [
    "Ministry of Defence, loose minute of 12 March 1976, file DEFE 24/2071. "
    "https://documents.theblackvault.com/documents/ufos/UK/defe-24-2071-1.pdf Supports: the loose minute's heading, "
    "the date at its foot and the signature block",
    "Customs of the Army, 1956, section 9 (The Regimental Rogue). "
    "https://regimentalrogue.com/srsub/army_customs_1956_sect9.htm Supports: the official letter and 'I have the "
    "honour to be, Sir'",
    "UK Mission to the United Nations, telegram No. 1071 of 21 September 1958 (National Security Archive). "
    "https://nsarchive.gwu.edu/sites/default/files/documents/4316143/Document-05-United-Kingdom-Mission-to-the-United.pdf "
    "Supports: the Foreign Office telegram's heading and its unnumbered first paragraph",
    "Ministry of Defence, draft memorandum by the Secretary of State for Defence, 1969, file CJ 3/2 (CAIN, Ulster "
    "University). https://cain.ulster.ac.uk/tna/1969/tna_CJ_3-2_1969-nd.pdf Supports: 'Copy No 15 of 45' and the form "
    "of a Defence Secretariat file reference",
    "The National Archives (UK), DEFE 24/3158 (former reference D/DS6/7/55/24), 1977, 'Secondments and Training "
    "Teams: British Military Mission to Saudi Arabia National Guard'. "
    "https://discovery.nationalarchives.gov.uk/details/r/C17137861 Supports: Defence Secretariat division 6 as the "
    "branch for secondments and training teams abroad; the reference in the papers is invented on this pattern",
    "The National Archives (UK), DEFE 24/1349 (former reference DS 6/7/20/86), 1976, 'Recruitment of ex-servicemen "
    "as mercenaries for Angola'. https://discovery.nationalarchives.gov.uk/details/r/C11243025 Supports: the same "
    "division held the file on mercenary recruiting",
]
# Staff the papers invent. None may share a family name with the pools the game draws staff and
# directors from (catalogue.POOLS): the director of the run of 2026-12-22 was the paper's paymaster.
INVENTED = ["GEORGE T. WHELAN", "Stanley Voss", "ARTHUR L. GEARY", "DENNIS M. KOVACH", "A. J. HOLROYD",
            "JOHN P. HARGROVE", "C. R. PENROSE", "PHILIP R. ASHBY", "E. W. LATHAM",
            "WARREN T. LINDQUIST", "RICHARD A. STOKELY", "HAROLD B. NYSTROM", "LEWIS F. CROWDER",
            "MARK D. PELLETIER", "R. H. MAITLAND", "D. K. STANNARD"]
# The longest a firm's line may be, so that its entry in the order paper takes three lines of the page.
FIRM_LINE_MOST = 140
NOTE = "(The paper is invented. Its form, its offices and the firms it names are from the sources above; the general form is a plain one of our own.)"

# The United States: the office that answers for military assistance abroad.
US_ISA = dated("us_isa", [
    ("1953.6.29", "The Secretary of Defense"),
    ("1993.7.5", "Assistant Secretary of Defense (International Security Affairs)"),
    ("1994.4.10", "Assistant Secretary of Defense (Regional Security Affairs)"),
    (None, "Assistant Secretary of Defense (International Security Affairs)")])
US_ISA_SHORT = dated("us_isa_short", [
    ("1953.6.29", "OSD"),
    ("1993.7.5", "ASD (ISA)"),
    ("1994.4.10", "ASD (RSA)"),
    (None, "ASD (ISA)")])
US_ISA_SIGN = dated("us_isa_sign", [
    ("1953.6.29", "for the Secretary of Defense"),
    (None, "for the Assistant Secretary")])
US_A_TO = selector("us_a_to", [(check("cm_charter = 5"), "The Director of Central Intelligence")],
                   "The Secretary of the Air Force")
US_A_AUDITOR = selector("us_a_auditor", [(check("cm_charter = 5"), "The Agency auditor on station")],
                        "The Air Force auditor on station")

# Britain: the minister, his office and the diplomats, as a paper of the day would write them.
UK_MINISTER = dated("uk_minister", [("1964.3.31", "the Minister of Defence"), (None, "the Secretary of State")])
UK_MINISTER_CAP = dated("uk_minister_cap", [("1964.3.31", "The Minister of Defence"), (None, "The Secretary of State")])
UK_TO = dated("uk_to", [("1964.3.31", "Minister (through Permanent Secretary)"), (None, "S of S (through PUS)")])
UK_PS = dated("uk_ps", [("1964.3.31", "PS/Minister"), (None, "PS/S of S")])
UK_PUS = dated("uk_pus", [("1964.3.31", "The Permanent Secretary"), (None, "The Permanent Under-Secretary of State")])
UK_FO = dated("uk_fo", [("1968.10.16", "Foreign Office"), (None, "Foreign and Commonwealth Office")])
UK_FO_CAPS = dated("uk_fo_caps", [("1968.10.16", "FOREIGN OFFICE"), (None, "FOREIGN AND COMMONWEALTH OFFICE")])
UK_REF = dated("uk_ref", [("1964.3.31", "MOD 41/7"), ("1985.1.1", "D/DS6/7/55/41"), (None, "MOD 41/7")])
# The attache an American embassy quotes: one for each service until the Defense Attache System of 1 July 1965.
US_ATTACHE = dated("us_attache", [("1965.6.30", "Army Attache"), (None, "Defense Attache")])

# A firm that would take a company's unpaid staff, and the firm a founding paper holds up as the
# pattern. Both are real and named only in their years (catalogue.FIRM_TABLE has the sources).
COMMUNIST = "OR = { has_government = communism has_government = maoism has_government = trotskyism }"
RIVAL = selector("rival", [
    ("cwic_merc_fam_sov = yes", "a competing technical bureau"),
    (COMMUNIST, "a competing technical bureau"),
    ("cwic_merc_fam_us = yes date < 1961.1.1", "Flying Tiger Line"),
    (f"cwic_merc_fam_us = yes {check(f'cm_name = {own_name(10)}')} date < 1989.8.7", "Flying Tiger Line"),
    ("cwic_merc_fam_us = yes date < 1987.1.1", "Dynalectron"),
    ("cwic_merc_fam_us = yes", "DynCorp"),
    (f"cwic_merc_fam_uk = yes {check(f'cm_name = {own_name(2)}')} date < 1975.1.1", "a competing charter company"),
    ("cwic_merc_fam_uk = yes date < 1975.1.1", "Airwork"),
    ("cwic_merc_fam_uk = yes date < 1989.1.1", "Control Risks"),
    ("cwic_merc_fam_uk = yes", "Saladin Security"),
    ("date < 1960.1.7", "Transocean Air Lines"),
    ("date < 1975.1.1", "Airwork"),
    ("date < 1987.1.1", "Vinnell"),
], "DynCorp")
PRECEDENT = selector("precedent", [
    ("cwic_merc_fam_sov = yes", "foreign military technical missions"),
    (COMMUNIST, "foreign military technical missions"),
    ("date < 1950.8.23", "the American Volunteer Group of 1941"),
    ("cwic_merc_fam_us = yes date < 1959.3.26", "Civil Air Transport"),
    ("cwic_merc_fam_us = yes date < 1976.7.1", "Air America"),
    ("cwic_merc_fam_us = yes date < 1987.1.1", "the Vinnell Corporation"),
    ("cwic_merc_fam_us = yes", "MPRI"),
    ("cwic_merc_fam_uk = yes date < 1967.1.1", "Airwork"),
    ("cwic_merc_fam_uk = yes date < 1973.1.1", "WatchGuard International"),
    ("cwic_merc_fam_uk = yes date < 1975.1.1", "Airwork"),
    ("cwic_merc_fam_uk = yes date < 1981.1.1", "KMS Limited"),
    ("cwic_merc_fam_uk = yes", "Defence Systems Limited"),
    ("date < 1959.3.26", "Civil Air Transport"),
    ("date < 1976.7.1", "Air America"),
    ("date < 1989.1.1", "the Vinnell Corporation"),
    ("date < 1999.1.1", "Executive Outcomes"),
], "MPRI")
# Firms that teach, for the paper on the training order.
BROCHURES = selector("brochures", [
    ("cwic_merc_fam_sov = yes", "Two foreign technical bureaus have sent proposals."),
    (COMMUNIST, "Two foreign technical bureaus have sent proposals."),
    ("date < 1960.1.7", "Airwork and Transocean have both sent brochures."),
    ("date < 1972.1.1", "Airwork has sent a brochure."),
    ("date < 1975.1.1", "Airwork and COFRAS have both sent brochures."),
    ("date < 1987.1.1", "Vinnell and Airwork have both sent brochures."),
], "MPRI and Vinnell have both sent brochures.")

# What a real company's own people did on the day its payroll failed. A person is named only in
# the years he ran the firm; any other company, or any later year, gets the plain line.
PAY_SCENE = selector("pay_scene", [
    (check(f"cm_name = {own_name(3)}") + " date < 1960.1.7",
     "Mr. Orvis M. Nelson addressed the flight crews in the Oakland hangar at 0800 and told them that no funds were on hand."),
    (check(f"cm_name = {own_name(1)}") + " date < 1952.6.30",
     "Mr. Whiting Willauer addressed the crews in the hangar at 0800 and told them that no funds were on hand."),
    (check(f"cm_name = {own_name(1)}") + " date < 1955.1.1",
     "Mr. Alfred T. Cox addressed the crews in the hangar at 0800 and told them that no funds were on hand."),
    (check(f"cm_name = {own_name(6)}") + " date < 1973.1.1",
     "Colonel David Stirling telephoned this morning. He has put in money of his own but cannot meet the whole sum."),
    ("cwic_merc_fam_uk = yes", "[CM_director] telephoned this morning. The company's bankers will not extend its overdraft."),
], "[CM_director] addressed the employees at 0800 and told them that no funds were on hand.")
PAY_ABROAD = selector("pay_abroad", [
    (check(f"cm_name = {own_name(3)}") + " date < 1960.1.7",
     "Three aircraft are at Wake Island and one is at Okinawa. Fuel at both stations is on credit, and the Okinawa agent has asked for cash."),
], "Fuel and stores at the out-stations are on credit. Two suppliers have asked for cash.")
SRC_OWN = [
    "Transocean Air Lines, Wikipedia (W). https://en.wikipedia.org/wiki/Transocean_Air_Lines Supports: Orvis Nelson, "
    "Oakland, the line's own station on Wake Island, the end of flying on 6 January 1960",
    "'End of a Golden Age', Transocean Air Lines alumni (TALOA). https://www.taloa.org/end-of-a-golden-age Supports: "
    "the payrolls the line missed after August 1959",
    "CIA, 'Civil Air Transport (CAT): A Proprietary Airline 1946-1955', vol. I. https://archive.org/details/CivilAirTransport "
    "Supports: Whiting Willauer's resignation as president in 1952 and Alfred T. Cox as president until 1 January 1955",
    "Watchguard International, Powerbase. https://powerbase.info/index.php/Watchguard_International Supports: David "
    "Stirling active in the company until 1972",
    "(What the heads of these companies say and do in the paper is invented: no such day is recorded.)",
]


# --- 1: the final account ---------------------------------------------------------------------
# The same event closes a contract for the company that did the work and for the government that
# ordered it, so the report is the contractor's own, whoever that was.

WORK_DONE = [
    "One course of eight weeks was run for 60 students, of whom 52 passed. In the third week two students were hurt when a mortar bomb fell short on the range. Live firing was stopped for four days.",
    "Three work sites and the road between them were guarded for the whole term. One attempt on the fuel store was driven off on the twelfth night without loss. The repair crews lost no working day.",
    "Twenty-two convoys were escorted. On the ninth day the lead vehicle of the fourth convoy struck a mine at a culvert reported clear. The column closed eleven hours late. No cargo was lost.",
    "Thirty-one vehicles and four guns were brought in over two routes. The recovery section worked by night after the first day, when it was fired on. Nine of the vehicles ran under their own power.",
    "Two hundred and fourteen persons were lifted in nine flights. The last aircraft left with the strip under small-arms fire and landed with holes in the tail. Every name on the lists was accounted for.",
    "The area was covered in eleven days, on foot and from the air. Forty map sheets were corrected and two river crossings found that are on no map. One patrol was followed for a day and was not engaged.",
    "Six officers served with the client's general staff for the full term. They drafted the mobilisation tables and ran two command post exercises. The Chief of Staff attended the second.",
    "The detachment worked with two battalions of the client's army for sixty days. Three camps were found and destroyed and a courier line was broken. The district road was open by day at the close.",
    "One thousand nine hundred tons were delivered to four distribution points. One bridge was decked with timber before laden lorries could cross it. Losses in transit were under two in a hundred.",
    "The formation held its sector for the term and took part in two attacks ordered by the client's command. It was relieved in the line on the last day and marched out complete.",
    "The formation reached the front in four days and held the road junction it was given until the client's reserves came up. It handed over its positions in good order.",
    "The task was carried out as ordered. No member of the party was identified and nothing was left on the ground. The details are in the annex, of which there is one copy.",
]
WORK_FAILED = [
    "The course opened eleven days late for want of ammunition and interpreters. Of 60 students, 23 were withdrawn by their units before the final exercise. The rest were examined on a shortened syllabus.",
    "The guard was spread over five sites where three had been agreed. The pumping station was entered on the nineteenth night and its switchgear burned. Work there stopped for the rest of the term.",
    "Fourteen convoys of twenty-two reached their destination. Two were turned back by ambush at the same river crossing. Six did not start, because the client's route reports arrived after the hour of departure.",
    "Eleven vehicles were recovered of some forty reported. The others had been stripped or burned before the party arrived. One recovery vehicle was lost when the track gave way under it.",
    "One hundred and twenty persons were brought out of some three hundred listed. The strip was closed by fire on the third day, and the second assembly point was never reached.",
    "Less than half the area was covered. The second patrol was seen on its first day and withdrawn, and cloud stopped air photography for a week. The report gives the northern sector from hearsay.",
    "The team was not admitted to the operations room after the first month. Its papers went to the Chief of Staff's office and were not answered. Two officers asked to be relieved.",
    "Two operations of three found nothing: word of each had gone ahead. On the third the detachment was ambushed as it withdrew. The district is as it was when the contract was signed.",
    "Deliveries reached two of four distribution points. The northern road was cut by flood in the second week and no aircraft could be found. About a third of the tonnage is still in the depot.",
    "The formation was committed by separate companies, against the terms of the contract. It gave ground twice and was withdrawn into reserve before the end of the term.",
    "The formation came up after the line had broken. It covered the withdrawal for two days and lost vehicles it could not recover.",
    "The task was not completed. The party was withdrawn by the alternate route when its local contact failed to appear. What was left behind is listed in the annex.",
]
RECALLED = "The contract was ended before its term on the sponsor's instruction. Staff and equipment were withdrawn in good order."


def account():
    rows = []
    for test, lines in (("cm_log_result^cm_log = 1", WORK_DONE), ("cm_log_result^cm_log > 1", WORK_FAILED)):
        rows += [(call("fam_us") + " " + check(test) + " " + check(f"cm_log_job^cm_log = {i}"), american(line))
                 for i, line in seq(lines) if american(line) != line]
        rows += [(check(test) + " " + check(f"cm_log_job^cm_log = {i}"), line) for i, line in seq(lines)]
    selector("log_exec", rows, RECALLED)
    selector("log_done", [(call("fam_us") + " " + check(f"cm_log_result^cm_log = {i}"), text) for i, text in
                          seq(["accomplished", "accomplished in part", "not accomplished"])] +
             [(check(f"cm_log_result^cm_log = {i}"), text) for i, text in
              seq(["carried out", "carried out in part", "not carried out"])], "ended by recall")
    selector("log_cas", [(check(f"cm_log_wia^cm_log = {i}"), text) for i, text in
                         ((2, "one officer wounded"), (3, "one officer missing"), (4, "one officer killed"),
                          (7, "one officer taken prisoner"))], "none")
    choices("log_kit", "cm_log_kit^cm_log", ["serviceable", "damaged", "written off"], "serviceable", start=0)
    selector("log_bn", [("OR = { " + check("cm_log_job^cm_log = 10") + " " + check("cm_log_job^cm_log = 11") + " }",
                         " Battalions lost: [?cm_log_loss^cm_log|0].")], "")
    choices("log_view", "cm_log_result^cm_log", [
        "The client's staff gave what was asked and gave it on time. The same team could do the same work again.",
        "The plan was sound. It was not followed after the second week, for reasons as much in the client's hands as in ours.",
        "The task was accepted on information that proved wrong. Those who went are not to blame for it."],
        "No judgement on the work is offered. It was not finished.")
    choices("log_rec", "cm_log_result^cm_log", [
        "That further contracts with this client be accepted.",
        "That the next contract with this client fix in writing who commands on the ground.",
        "That no further contract be signed with this client until its staff has answered the attached questions."],
        "That the unspent balance be settled with the client before new work is discussed.")
    choices("log_firm", "cm_log_firm^cm_log", FIRMS, "An independent company")
    selector("log_author", [(check("cm_log_by^cm_log = 1"), "[CM_log_firm]"),
                            (check("cm_log_by^cm_log = 2"), "The company of [?cm_log_prov^cm_log.GetNameDef]")],
             "[CM_company]")
    selector("log_officer", [(check("cm_log_first^cm_log > 0"), "[CM_log_person]")], "the contractor's manager")
    # A squad and an outlay are the sponsor's own company's; a hired firm reports neither.
    selector("log_team", [(check("cm_log_by^cm_log > 0"), "the contractor's own staff")] +
             [(check(f"cm_log_s^cm_log = {i}"), "Squad " + s) for i, s in enumerate(CALLSIGNS)], "the contractor's own staff")
    for family, line in (("us", " Outlay $[?cm_log_cost^cm_log|0]M."), ("uk", " The outlay was US$[?cm_log_cost^cm_log|0]M."),
                         ("gen", " Spent: $[?cm_log_cost^cm_log|0]M.")):
        selector("log_outlay_" + family, [(check("cm_log_by^cm_log = 0"), line)], "")
    selector("log_signer", [(check("cm_log_by^cm_log = 0"), "[CM_director]\\nDirector")], "Contract Manager")


account()
paper(1, {"us": "Contract After Action Report", "uk": "Report on Completion", "gen": "Final Report on a Contract"}, {
    "us": doc("""
HEADQUARTERS, [CM_log_author]
[DATE]
SUBJECT: [CM_logjob], [?cm_log_country^cm_log.GetName]
TO: [CM_us_isa]

1. Reporting Officer: [CM_log_officer].
2. Task Organization: [CM_log_team].
3. Execution: [CM_log_exec]
4. Results: Mission [CM_log_done]. Casualties: [CM_log_cas]. Equipment: [CM_log_kit].[CM_log_bn]
5. Settlement: $[?cm_log_paid^cm_log|0]M received.[CM_log_outlay_us]
6. Commander's Analysis: [CM_log_view]
7. Recommendation: [CM_log_rec]

FOR THE COMMANDER:
[CM_log_signer]"""),
    "uk": doc("""
[CM_log_author]
[DATE]
To: [CM_uk_pus], Ministry of Defence
Contract: [CM_logjob], [?cm_log_country^cm_log.GetName]

Sir,
I have the honour to submit the report on the above contract, which closed today.
1. The work was in the charge of [CM_log_officer], with [CM_log_team].
2. [CM_log_exec]
3. Result: [CM_log_done]. Our casualties: [CM_log_cas]. Stores: [CM_log_kit].[CM_log_bn]
4. US$[?cm_log_paid^cm_log|0]M has been received.[CM_log_outlay_uk]
5. [CM_log_view]
6. Recommendation. [CM_log_rec]
I have the honour to be, Sir,
Your obedient servant,
[CM_log_signer]"""),
    "gen": doc("""
[CM_log_author]
[DATE]
To: the Minister of Defence
Subject: [CM_logjob] for [?cm_log_country^cm_log.GetNameDef]

1. The contract closed today. In charge: [CM_log_officer], with [CM_log_team].
2. Course of the work. [CM_log_exec]
3. Result: [CM_log_done]. Casualties: [CM_log_cas]. Equipment: [CM_log_kit].[CM_log_bn]
4. Accounts. Received: $[?cm_log_paid^cm_log|0]M.[CM_log_outlay_gen]
5. Assessment. [CM_log_view]
6. Proposal. [CM_log_rec]

[CM_log_signer]"""),
}, {1: {"us": "File it with the register.", "uk": "Place it in the register.", "gen": "Open the register."},
    2: {"us": "Accept the report.", "uk": "Noted.", "gen": "File the report."}},
    SRC_FORMS_US + SRC_FORMS_UK + SRC_OFFICES_US + SRC_OFFICES_UK + [NOTE])


# --- 2: the payroll is missed ------------------------------------------------------------------

paper(2, {"us_a": "Deficiency of Company Funds", "us_b": "Non-payment of Payroll", "us_c": "Request for Bridge Funding",
          "uk": "Pay for the Month", "gen": "Wages Not Paid"}, {
    "us_a": doc("""
[CM_company]
[?cm_base.GetName], [DATE]
TO: [CM_us_a_to]

1. Payroll for the month just closed, in the amount of $[?cm_payroll|1]M, was not met.
2. [CM_pay_scene]
3. [CM_doc_person] replied for the employees. They will complete the work now in hand. They will not accept new work until the month is paid.
4. [CM_pay_abroad]
5. The mechanics have given notice that work on the overhaul line will stop on Friday.
6. An advance of $10M is requested against sums due the company for government work.
7. [CM_us_a_auditor] recommends against it. He states that the company's books for the month are not closed.

For the President:
GEORGE T. WHELAN
Treasurer"""),
    "us_b": doc("""
DISPOSITION FORM
REFERENCE: [CM_company], Comptroller
TO: Director   FROM: Comptroller   DATE: [DATE]

1. The company owes its employees $[?cm_payroll|1]M for the month just closed. The operating account cannot cover it.
2. The bank declined the transfer at 0940 this date. The paymaster, Stanley Voss, informed the detachment commanders at 1100.
3. At 1400 [CM_doc_person] delivered a petition bearing 41 signatures. It asks for payment in full by Friday and for the allotments to families in the United States to be paid first.
4. Seven employees have asked for their contracts and passports. Two have been interviewed by [CM_rival]. Four hold ratings we cannot replace in under ninety days.
5. It is requested that the Department of Defense advance $10M against future contract receipts.
6. The General Counsel does not concur. He holds that one advance will be read as a guarantee of every payroll that follows.
7. A decision is needed by 1200 Thursday.

ARTHUR L. GEARY
Comptroller"""),
    "us_c": doc("""
[CM_company]
[DATE]
MEMORANDUM FOR Under Secretary of Defense for Policy

1. References:
a. Payroll register for the month just closed.
b. Bank notice of yesterday's date.
2. [CM_company] could not fund its payroll of $[?cm_payroll|1]M. Direct deposits to 212 employees were returned this morning.
3. The field staff learned of it from home. Spouses called the team house before headquarters did.
4. [CM_doc_person] reports for the field staff that work will continue through Friday. Nine employees have open offers from [CM_rival] at higher pay.
5. No client has been told. The first call from one is expected Monday.
6. Request $10M in bridge funding. The Office of General Counsel nonconcurs, citing the lack of an existing obligation.
7. POC is the undersigned.

DENNIS M. KOVACH
Chief Financial Officer"""),
    "uk": doc("""
LOOSE MINUTE
[CM_uk_ref]
[CM_uk_to]
[CM_company]: PAY FOR THE MONTH
Reference: A. Company letter of yesterday's date.

1. At Reference A [CM_company] reports that it cannot pay US$[?cm_payroll|1]M due to its staff for the month just ended.
2. [CM_pay_scene] He asks for US$10M by Friday.
3. Thirty-eight employees have signed a letter to the company. The first name is that of [CM_doc_person], whose team is due to leave on Monday. He writes that no one will board until the families' allotments are paid.
4. The options are:
a. to advance the money and accept that the company will come to us again;
b. to refuse, and lose the Monday team and perhaps the client.
5. The Treasury opposes any advance. The [CM_uk_fo] supports one, as the client has already announced the team's arrival.
6. We recommend (a), on condition that our accountant sees the books.

[DATE]
A. J. HOLROYD
Assistant Secretary"""),
    "gen": doc("""
MINISTRY OF DEFENCE, Finance Department
[DATE]
To: the Minister
Subject: [CM_company]

1. [CM_company] did not pay its wages for the month just ended. The sum owed is $[?cm_payroll|1]M. Its account at the bank is empty.
2. [CM_director] came to the Ministry this morning. He asks for $10M within the week, to be repaid from future contracts.
3. A letter from the staff at [?cm_base.GetName] was handed in at noon. It carries 38 signatures. The first is that of [CM_doc_person]. They will finish the work in hand and take no new work until they are paid.
4. Seven of the signatories have asked for their papers. Our attache reports that [CM_rival] has approached two of them.
5. The Ministry of Finance is against an advance. It expects a second request within the quarter.
6. This Department is for it. To raise such a staff again would cost more than $10M and take a year.
7. Your decision is requested by Thursday.

Head of the Finance Department"""),
}, {1: {"us": "Approve the advance of $10M.", "uk": "Approve the advance.", "gen": "Grant the advance of $10M."},
    2: {"us": "Disapprove the advance.", "uk": "Refuse it.", "gen": "Refuse the advance."}},
    SRC_FORMS_US + SRC_FORMS_US_A + SRC_FORMS_US_C + SRC_FORMS_UK + SRC_OFFICES_US + SRC_OFFICES_UK + SRC_OWN + [NOTE])


# --- 10 and 26: the press has the story --------------------------------------------------------
# 10 when the work was abroad (the embassy there reports), 26 when it was at home.

paper(10, {"us": "Press Inquiry", "uk": "Press Inquiry", "gen": "Press Inquiry"}, {
    "us": doc("""
TELEGRAM. IMMEDIATE
FROM: AmEmbassy [?cm_leak_client.GetNonIdeologyName]
TO: SecState
Subject: [CM_company] Personnel

1. Washington Post correspondent called on press attache 1630 local. Has passenger list for charter which landed last week, and photograph of two crates with stenciling legible.
2. List carries 31 names. Correspondent has matched six to US Army retired rolls. Has also traced charter payment to an account used by DOD contracting office.
3. He asked three questions: who employs these people, who paid for aircraft, whether Congress was informed. Said story runs tomorrow with or without reply.
4. Foreign Minister called me in at 1800. Host government will say it hired a private American company and knows nothing of any USG role. He asked that we say nothing to contradict this.
5. [CM_us_attache] believes denial will not survive the photograph. Recommends we acknowledge contract and call it commercial.
6. Station disagrees. An acknowledgement confirms the account, and same account pays for other work in area.
7. Request guidance by 0600 Zulu."""),
    "uk": doc("""
Cypher/OTP
FROM [?cm_leak_client.GetNonIdeologyName] TO [CM_uk_fo_caps]
No. 412 of [DATE]. IMMEDIATE

The Sunday Times correspondent came to see me this afternoon. He holds a list of nine British subjects now serving here with [CM_company], with their former regiments, and knows by whom their air fares were paid.
2. I told him that I could not discuss it. He said that his paper had enough to print on Sunday and that he had come only as a courtesy.
3. Two of the nine left the Army this year. If their names appear, questions in the House are certain.
4. The Military Attache would have us say plainly that a private company employs them. In his view the public will accept this, and the paper has the receipts.
5. I disagree. Any statement that we know their employer invites the question of when we knew.
6. The correspondent will telephone at noon tomorrow. I should be grateful for instructions before then."""),
    "gen": doc("""
TELEGRAM. URGENT
From: the Embassy in [?cm_leak_client.GetNameDef]
To: the Minister of Foreign Affairs
[DATE]

1. A Reuters correspondent called at the Embassy today. He has a list of the staff of [CM_company] working in this country and a copy of one payment order from our Ministry of Defence.
2. He asked who employs them and who pays. I answered that I had no instructions. He will send his report tomorrow evening.
3. The Foreign Ministry here asked me this afternoon to say nothing. Its own statement will name a private company and no government.
4. The military attache advises that we admit the contract and call it commercial. He thinks the payment order cannot be explained away.
5. I advise silence. An admission will bring questions about the other contracts.
6. I request instructions by noon tomorrow.

The Ambassador"""),
}, {1: {"us": "Acknowledge the contract.", "uk": "Say that a private company employs them.", "gen": "Admit the contract."},
    2: {"us": "No comment.", "uk": "Decline to comment.", "gen": "Say nothing."}},
    SRC_FORMS_US + SRC_FORMS_UK + SRC_OFFICES_US + SRC_OFFICES_UK + [NOTE])

paper(26, {"us": "Press Inquiry", "uk": "Press Inquiry", "gen": "Press Inquiry"}, {
    "us": doc("""
MEMORANDUM FOR: The Secretary of Defense
[DATE]
SUBJECT: Press inquiry. [CM_company]

1. A reporter for the Washington Post telephoned the press desk at 1100. He has the company's contract with this Department and the names of eleven of its employees.
2. He asked whether the Department pays the company, from what appropriation, and whether the Armed Services Committees were informed. His story runs Sunday.
3. The press desk proposes to confirm the contract in two sentences and to give no figures. It expects the story to die within the week.
4. The security office objects. The names came from inside, and a statement tells the source that his papers were genuine.
5. A decision is needed by 1800 tomorrow.

[CM_us_action]"""),
    "uk": doc("""
LOOSE MINUTE
[CM_uk_ref]
[CM_uk_ps]
[CM_company]: PRESS INQUIRY

1. A reporter from the Sunday Times telephoned the press office at 1100. He has the company's contract with this Department and the names of eleven of its staff.
2. He asked whether the Department pays the company, from which Vote, and whether Parliament was told. He prints on Sunday.
3. The press office proposes to confirm the contract in two sentences and to give no figures. It expects the story to be dropped within the week.
4. Security objects. The names came from inside, and a statement tells the source that his papers were genuine.
5. A decision by [CM_uk_minister] is needed before 1800 tomorrow.

[DATE]
[CM_uk_as]
Assistant Secretary"""),
    "gen": doc("""
MINISTRY OF DEFENCE, Press Office
[DATE]
To: the Minister
Subject: [CM_company]

1. A reporter telephoned this office at 1100. He has the company's contract with this Ministry and the names of eleven of its staff.
2. He asked whether the Ministry pays the company, from which vote, and whether the Assembly was told. He prints on Sunday.
3. The Press Office proposes to confirm the contract in two sentences and give no figures. It expects the story to be dropped within the week.
4. The Security Department objects. The names came from inside, and a statement tells the source that his papers were genuine.
5. Your decision is needed before 1800 tomorrow.

Head of the Press Office"""),
}, {1: "Confirm the contract.", 2: {"us": "No comment.", "uk": "Decline to comment.", "gen": "Say nothing."}},
    SRC_FORMS_US + SRC_FORMS_UK + SRC_OFFICES_US + SRC_OFFICES_UK + [NOTE])


# --- 20: who is to have the order --------------------------------------------------------------

# What a delay of thirty days would cost, by kind of work: the reply to the office that wants a tender.
URGENCY = by_number("urgency", "cm_job", [
    "The requesting command states that a delay of thirty days will cost it the present class of 140 officer candidates.",
    "The engineers state that the repair crews will not go back to the sites without a guard, and that the dry season ends in six weeks.",
    "The quartermaster states that two columns were lost on the road last month and that the drivers have refused the next.",
    "The ordnance service states that the vehicles are being stripped where they stand, and that in thirty days there will be nothing to recover.",
    "The command on the spot states that the airstrip can be held for ten days at most.",
    "The planning staff states that its maps of the area are twenty years old and that no operation can be planned on them.",
    "The general staff states that the planning cycle opens on the first of next month, with the advisers or without them.",
    "The district command states that it holds the towns by day only, and that the harvest will go to whoever holds the villages.",
    "The relief commissioner states that stocks at the distribution points will last eighteen days.",
    "The general staff states that the front is short of infantry now and that the next draft is five months from ready.",
    "The front command states that it has no reserve behind the threatened sector and cannot form one in under a month.",
    "The service concerned states that the opening will not last, and asks that as few offices as possible see this paper.",
], "")


def sources_on_offer():
    """The lines of the order paper that list the firms: one for each place on the shortlist."""
    odds = {"us": "Estimated likelihood of completion [?cm_win1|0] in 100.",
            "uk": "We rate its chance of success at [?cm_win1|0] in 100.",
            "gen": "Chance of success: [?cm_win1|0] in 100."}
    rows = []
    for i, row in seq(FIRM_TABLE):
        lines = [(None, row["line"])] if isinstance(row["line"], str) else row["line"]
        for last, text in lines:
            rows.append((check(f"cm_short1 = {i}") + (f" date < {day(last, 1)}" if last else ""), text))
    selector("firm_line_1", rows, "A company formed by former staff of a state company.")
    for k in (2, 3):
        copied(f"firm_line_{k}", "firm_line_1", [("cm_short1", f"cm_short{k}")])
    first = "\\na. [CM_short1]. [CM_firm_line_1] "
    selector("src1", [(call("fam_" + family) + " " + check("cm_short1 > 0"), first + odds[family]) for family in ("us", "uk")] +
             [(check("cm_short1 > 0"), first + odds["gen"])], "")
    selector("src2", [(check("cm_short2 > 0"), "\\nb. [CM_short2]. [CM_firm_line_2] [?cm_win2|0] in 100.")], "")
    # The last place on the list: the country's own company instead of a third firm (the page holds
    # five options), or the word that there is no one to ask.
    own = "cwic_merc_has_company = yes cwic_merc_d_own_ready = yes"
    line = "[CM_company], our own. Its staff would be asked for a plan."
    selector("src3", [(own + " " + check("cm_short2 > 0"), "\\nc. " + line),
                      (own + " " + check("cm_short1 > 0"), "\\nb. " + line), (own, "\\na. " + line),
                      (check("cm_short3 > 0"), "\\nc. [CM_short3]. [CM_firm_line_3] [?cm_win3|0] in 100."),
                      (check("cm_short1 > 0"), "")],
             " none. No firm on the list takes this kind of work today. The order can go to open tender.")


sources_on_offer()
ENGAGE = {k: {"us": f"Award to [CM_short{k}].", "uk": f"Engage [CM_short{k}].", "gen": f"Engage [CM_short{k}]."}
          for k in (1, 2, 3)}
paper(20, {"us": "Selection of Contractor", "uk": "Choice of Contractor", "gen": "Choice of Contractor"}, {
    "us": doc("""
DISPOSITION FORM
SUBJECT: Contract for [CM_job]
TO: Secretary of Defense   FROM: [CM_us_isa_short]   DATE: [DATE]

1. Action Requested: Selection of a source for the work described below.
2. Schedule: [CM_job] ([CM_privacy]). Term [?cm_term|0] days. Price $[?cm_quote|0]M, one quarter payable on signature. Risk to contractor personnel [?cm_threat|0] in 100.[CM_order_grade]
3. Sources considered:[CM_src1][CM_src2][CM_src3]
4. The Comptroller objects to an award without competition and asks for an open tender of thirty days. [CM_urgency]
5. Funds are available and will be set aside on selection.

JOHN P. HARGROVE, Colonel, USA
[CM_us_isa_sign]"""),
    "uk": doc("""
LOOSE MINUTE
[CM_uk_ref]
[CM_uk_ps]
[CM_job]: CHOICE OF CONTRACTOR

1. [CM_uk_minister_cap] is asked to choose a contractor for this work: [CM_job] ([CM_privacy]), [?cm_term|0] days, US$[?cm_quote|0]M, a quarter on signature. We put the risk to the contractor's staff at [?cm_threat|0] in 100.[CM_order_grade]
2. The firms which could begin at once are:[CM_src1][CM_src2][CM_src3]
3. Contracts Branch wishes to go to open tender for thirty days. [CM_urgency]
4. Finance Branch confirms that the full sum can be set aside.

[DATE]
C. R. PENROSE"""),
    "gen": doc("""
MINISTRY OF DEFENCE, Contracts Department
[DATE]
To: the Minister
Subject: [CM_job]

1. The Minister's decision is requested on who is to have this order.
2. Terms: [CM_job] ([CM_privacy]). [?cm_term|0] days. Fee $[?cm_quote|0]M, one quarter on signature. Risk to the contractor's staff: [?cm_threat|0] in 100.[CM_order_grade]
3. Firms able to begin at once:[CM_src1][CM_src2][CM_src3]
4. The Finance Department asks for an open tender of thirty days. [CM_urgency]
5. The whole fee is set aside on the day of the decision.

Head of the Contracts Department"""),
}, {1: {"us": "Advertise for thirty days.", "uk": "Go to open tender.", "gen": "Put the order to open tender."},
    2: ENGAGE[1], 3: ENGAGE[2], 4: ENGAGE[3],
    5: {"us": "Assign [CM_company].", "uk": "Give it to [CM_company].", "gen": "Give it to [CM_company]."},
    6: {"us": "Cancel the requirement.", "uk": "Drop the requirement.", "gen": "Withdraw the order."}},
    SRC_FORMS_US + SRC_FORMS_UK + SRC_OFFICES_US + SRC_OFFICES_UK +
    ["(The firms listed in the paper and what is said of each: catalogue.FIRM_TABLE, with a source for every row.)", NOTE])


# --- 22: the founding paper --------------------------------------------------------------------

selector("like_private", [("date < 1960.1.7", ", after the pattern of Transocean Air Lines"),
                          ("date < 1961.1.1", ", after the pattern of California Eastern Airways"),
                          ("date < 1975.1.1", ", after the pattern of the Dynalectron Corporation"),
                          ("date < 1987.1.1", ", after the pattern of the Vinnell Corporation")],
         ", after the pattern of MPRI")
selector("like_front", [("date < 1950.8.23", ""), ("date < 1959.3.26", ", after the pattern of Civil Air Transport"),
                        ("date < 1976.7.1", ", after the pattern of Air America")], "")
# The Senate's Church Committee sat from 27 January 1975 and reported on 29 April 1976.
selector("gc_reason", [("date > 1975.1.26 date < 1976.4.30",
                        "The Senate committee under Senator Church has begun work and will ask for a list of proprietaries.")],
         "He holds that a proprietary, once exposed, cannot be defended before Congress.")
SRC_FOUNDING = [
    "Flying Tigers, Wikipedia (W). https://en.wikipedia.org/wiki/Flying_Tigers Supports: the American Volunteer "
    "Group of 1941, recruited through a private company with government approval",
    "'Flying Tigers', Air & Space Forces Magazine. https://www.airandspaceforces.com/article/0258tigers/ Supports: "
    "the President's approval and the one-year contracts with the Central Aircraft Manufacturing Company",
    "US Senate, 'Church Committee'. https://www.senate.gov/about/powers-procedures/investigations/church-committee.htm "
    "Supports: the committee's dates, 27 January 1975 to 29 April 1976",
    "CIA, 'CIA Acquires CAT'. https://www.cia.gov/stories/story/cia-acquires-cat Supports: Civil Air Transport as an "
    "agency proprietary from 23 August 1950",
]
selector("cia_pattern", [
    ("date < 1950.8.23", "The Central Intelligence Agency favors (e) for operations requiring commercial cover."),
    ("date < 1959.3.26", "The Central Intelligence Agency favors (e) and points to its experience with Civil Air Transport."),
    ("date < 1976.7.1", "The Central Intelligence Agency favors (e) and points to its experience with Air America."),
], "The Central Intelligence Agency favors (e) and points to its past experience with proprietary airlines.")
dated("uk_private", [
    ("1966.12.31", "on commercial lines"),
    ("1993.10.31", "on the lines of Airwork"),
    (None, "on the lines of Defence Systems Limited"),
])
paper(22, {"us": "Establishment of a Military Services Company", "uk": "Proposed Military Company",
           "gen": "A Company for Military Services Abroad"}, {
    "us": doc("""
MEMORANDUM FOR: The Secretary of Defense
[DATE]

1. Action Requested: It is requested that you select a form of organization for the company discussed last week.
2. All five forms require $20M in working capital and $5M in expenses. The company will be located in [Root.Capital.GetCapitalVictoryPointName].
3. Forms available:
a. Government corporation. Directors named by this Department. Its work will be attributed to the United States.
b. Private corporation[CM_like_private]. Cheapest to run. Employees will leave if pay is late.
c. Volunteer corps. Limited to friendly and allied governments.
d. Veterans' association. Experienced personnel, low training costs.
e. Proprietary[CM_like_front]. Hardest to trace.
4. The Army favors (b). [CM_cia_pattern]
5. The General Counsel opposes (e). [CM_gc_reason]
6. [CM_director] has agreed to serve as director under any form but (c).

PHILIP R. ASHBY
Special Assistant"""),
    "uk": doc("""
Copy No. 3 of 12
MINISTRY OF DEFENCE
MEMORANDUM BY THE LEGAL ADVISER

1. Ministers have agreed in principle that a company should be formed to supply military services overseas. This paper sets out the forms it might take.
2. In each case the capital would be US$20M and the costs of formation US$5M. The office would be in [Root.Capital.GetCapitalVictoryPointName].
3. The forms are:
a. a public corporation, with a board appointed by [CM_uk_minister];
b. a private limited company, [CM_uk_private];
c. a volunteer corps, serving friendly governments only;
d. an ex-Service association, which could recruit through the regiments;
e. a trading company in Jersey, with no visible connection with this Department.
4. The Treasury prefers (b). The [CM_uk_fo], speaking also for another service, prefers (e).
5. I must advise against (e). If a director were questioned in court, the connection would come out in a day.
6. [CM_director], who retires this year, is willing to serve as director.

[DATE]"""),
    "gen": doc("""
MINISTRY OF DEFENCE, Legal Department
[DATE]
To: the Minister
Subject: The legal form of the company

1. The Government has decided in principle to form a company that will sell military services to other states. The Minister is asked to choose its form.
2. Under every form the State provides $20M of capital and $5M for the costs of formation. The seat of the company will be [Root.Capital.GetCapitalVictoryPointName].
3. The forms:
a. a state corporation under this Ministry. Loyal, and known to all as ours;
b. a private company with one quiet shareholder. Cheap to run. Its staff leave when pay is late;
c. a corps of volunteers, which may serve only governments friendly to ours;
d. an association of former soldiers. Experienced, and cheap to recruit and to pay;
e. a trading company registered abroad, with no link to the State on paper.
4. The General Staff prefers (a). The intelligence service prefers (e).
5. This Department advises against (e). A link that exists only off paper cannot be defended in a court or before the Assembly.
6. [CM_director] is willing to serve as director.

Head of the Legal Department"""),
}, {1: {"us": "Government corporation.", "uk": "A public corporation.", "gen": "A state corporation."},
    2: {"us": "Private corporation.", "uk": "A private limited company.", "gen": "A private company."},
    3: {"us": "Volunteer corps.", "uk": "A volunteer corps.", "gen": "A corps of volunteers."},
    4: {"us": "Veterans' association.", "uk": "An ex-Service association.", "gen": "An association of former soldiers."},
    5: {"us": "Proprietary.", "uk": "A trading company in Jersey.", "gen": "A trading company abroad."},
    6: "Leave the paper unsigned."},
    SRC_FORMS_US + SRC_FORMS_UK + SRC_OFFICES_US + SRC_OFFICES_UK + SRC_FOUNDING + [NOTE])


# --- 23: the staff's plan for a tender ---------------------------------------------------------

MISSION = by_number("plan_mission", "cm_brief", [
    "Train one intake of the client's officers and sergeants to the agreed syllabus.",
    "Guard the client's work sites and the crews on them.",
    "Escort the client's supply columns between depot and front.",
    "Recover the client's abandoned vehicles and guns to a place of repair.",
    "Bring out the persons on the client's lists.",
    "Survey the area named by the client and report on it.",
    "Serve on the client's general staff for the planning term.",
    "Assist the client's forces against the insurgents in the district named.",
    "Move relief stores from the client's depots to the distribution points.",
    "Fight under the client's command for the term of the contract.",
    "Hold the sector given by the client until its own reserves arrive.",
    "Carry out the task described in the sealed annex.",
], "")
PLAN_NOTE = by_number("plan_note", "cm_brief", [
    "The client's training area has one range, and the artillery school has it three days a week.",
    "The sites are forty kilometres apart on one road. The client has offered no transport.",
    "The client's army has offered fuel, but no guards beyond the railway.",
    "Two bridges on the recovery route will not take a laden transporter.",
    "The only strip takes one aircraft at a time, and it floods.",
    "The client's own maps of the area are twenty years old.",
    "The client's Chief of Staff did not ask for advisers. His Minister did.",
    "The district police and the army do not show each other their reports.",
    "Two bridges on the northern road will not take a laden ten-tonner.",
    "The client proposes to split the formation among three of its own brigades. The contract forbids it.",
    "The client's front command cannot say where its own forward units are.",
    "The local contact is known to the client by a first name only.",
], "")
# The third course (a rested squad instead of the best one) and the note when no course can be manned.
PK3 = {"us": "\\nc. Course C. Squad [CM_pk3_call] ([CM_pk3_role]), holding the first squad back. Success [?cm_pk3_odds|0], wounded [?cm_pk3_injury|0], exposure [?cm_pk3_leak|0]. Cost $[?cm_pk3_cost|0]M.",
       "uk": "\\nc. Plan C. Squad [CM_pk3_call] ([CM_pk3_role]), keeping the first squad in hand. Success [?cm_pk3_odds|0], wounded [?cm_pk3_injury|0], exposure [?cm_pk3_leak|0]. Outlay US$[?cm_pk3_cost|0]M.",
       "gen": "\\nc. Squad [CM_pk3_call] ([CM_pk3_role]), keeping the first squad at home. Success [?cm_pk3_odds|0], wounded [?cm_pk3_injury|0], exposure [?cm_pk3_leak|0]. Cost $[?cm_pk3_cost|0]M."}
PK_NOTE = ("\\n\\nNOTE. No plan can be manned today. There is no squad at strength and rested, no officer free, "
           "no money for the outlay, or the company's level or standing is too low for work of this kind.")
paper(23, {"us": "Contract Plan", "uk": "Outline Plan", "gen": "Plan for a Tender"}, {
    "us": doc("""
Copy No. 2 of 4 copies
[CM_company], Operations
[DATE]
CONTRACT PLAN: [CM_brief], [?cm_employer.GetName]

1. SITUATION. The Government of [?cm_employer.GetNameDef] asks for [?cm_period|0] days of [CM_brief]. Fee $[?cm_fee|0]M. Risk [?cm_risk|0] in 100. [CM_plan_note]
2. MISSION. [CM_plan_mission]
3. EXECUTION. [CM_person] commands. Load: [CM_load].
a. Course A. Squad [CM_pk1_call] ([CM_pk1_role]) as it stands. Success [?cm_pk1_odds|0], wounded [?cm_pk1_injury|0], exposure [?cm_pk1_leak|0]. Cost $[?cm_pk1_cost|0]M.
b. Course B. The same squad with added transport, a surgeon and a reserve party. Success [?cm_pk2_odds|0], wounded [?cm_pk2_injury|0], exposure [?cm_pk2_leak|0]. Cost $[?cm_pk2_cost|0]M.[CM_pk3_line]
4. SERVICE SUPPORT. Costs are met by the company whatever the result. The client pays one quarter on signature and the balance on completion.
5. COMMAND AND SIGNAL. [CM_person] requests Course B. The Comptroller requests Course A as the cheaper.[CM_pk_note]

Acknowledge.
[CM_director]"""),
    "uk": doc("""
Copy No. 2 of 4
[CM_company]
[DATE]
[CM_brief]: [?cm_employer.GetName]. OUTLINE PLAN
Refs: A. Tender of the Government of [?cm_employer.GetNameDef].

1. Requirement. [CM_plan_mission] The term is [?cm_period|0] days, the fee US$[?cm_fee|0]M and the risk [?cm_risk|0] in 100.
2. Command. [CM_person]. Stores: [CM_load].
3. Plans.
a. Plan A. Squad [CM_pk1_call] ([CM_pk1_role]) as it stands. Success [?cm_pk1_odds|0], wounded [?cm_pk1_injury|0], exposure [?cm_pk1_leak|0]. Outlay US$[?cm_pk1_cost|0]M.
b. Plan B. As Plan A, with more vehicles, a doctor and a reserve. Success [?cm_pk2_odds|0], wounded [?cm_pk2_injury|0], exposure [?cm_pk2_leak|0]. Outlay US$[?cm_pk2_cost|0]M.[CM_pk3_line]
4. Remarks. [CM_plan_note] [CM_person] asks for Plan B. The Secretary to the Company prefers Plan A as the cheaper.[CM_pk_note]

E. W. LATHAM
Captain
for Operations Officer"""),
    "gen": doc("""
[CM_company], Operations Section
[DATE]
To: the Director
Subject: Tender of [?cm_employer.GetNameDef]. [CM_brief]

1. Task. [CM_plan_mission] Term: [?cm_period|0] days. Fee: $[?cm_fee|0]M. Risk: [?cm_risk|0] in 100.
2. In command: [CM_person]. Equipment: [CM_load].
3. Ways of doing it:
a. Squad [CM_pk1_call] ([CM_pk1_role]) as it stands. Success [?cm_pk1_odds|0], wounded [?cm_pk1_injury|0], exposure [?cm_pk1_leak|0]. Cost $[?cm_pk1_cost|0]M.
b. The same squad with more transport, a doctor and a reserve. Success [?cm_pk2_odds|0], wounded [?cm_pk2_injury|0], exposure [?cm_pk2_leak|0]. Cost $[?cm_pk2_cost|0]M.[CM_pk3_line]
4. Remarks. [CM_plan_note] [CM_person] asks for (b). The accountant prefers (a) as the cheaper.
5. The company bears the cost whatever the result. The client pays a quarter on signature and the rest on completion.[CM_pk_note]

Head of Operations"""),
}, {1: {"us": "Course A.", "uk": "Plan A.", "gen": "Approve (a)."},
    2: {"us": "Course B.", "uk": "Plan B.", "gen": "Approve (b)."},
    3: {"us": "Course C.", "uk": "Plan C.", "gen": "Approve (c)."},
    4: "Decline the tender."},
    SRC_FORMS_US + SRC_FORMS_UK + [NOTE])


# --- The company's own affairs and the contracts in hand --------------------------------------
# One American and one British version serve all three periods: the offices and the staff who sign
# change by date. A company's internal papers (8, 9, 25) read the same in Britain as elsewhere.

GEN_NOTE = "(The paper is invented. The general form is a plain one of our own.)"
OWN_NOTE = "(The paper is invented. Its form and its offices are from the sources above; the general form is a plain one of our own.)"
SRC_OWN_FORMS = SRC_FORMS_US + SRC_FORMS_UK + SRC_OFFICES_US + SRC_OFFICES_UK + [OWN_NOTE]

# Invented staff, a new name in each period (INVENTED above).
US_ACTION = dated("us_action", [("1959.12.31", "WARREN T. LINDQUIST, Colonel, USAF\\nMilitary Assistant"),
                                ("1979.12.31", "JOHN P. HARGROVE, Colonel, USA\\nMilitary Assistant"),
                                (None, "RICHARD A. STOKELY, Colonel, USA\\nMilitary Assistant")])
US_OPS = dated("us_ops", [("1959.12.31", "HAROLD B. NYSTROM\\nOperations Manager"),
                          ("1979.12.31", "LEWIS F. CROWDER\\nDirector of Operations"),
                          (None, "MARK D. PELLETIER\\nVice President, Operations")])
UK_AS = dated("uk_as", [("1959.12.31", "R. H. MAITLAND"), ("1979.12.31", "A. J. HOLROYD"), (None, "D. K. STANNARD")])

paper(3, {"us": "Employee Grievance", "uk": "Memorial from the Staff", "gen": "Memorandum from the Staff"}, {
    "us": doc("""
MEMORANDUM FOR: [CM_us_isa]
[DATE]
SUBJECT: [CM_company]. Employee grievance

1. On Monday [CM_doc_person] and two other team leaders handed the president of the company, [CM_director], a statement signed by 34 employees.
2. The statement lists nine claims the company has not paid. Four are death benefits owed to next of kin, the oldest fourteen months old. Five are disability claims. It also asks that the overseas differential reduced last year be restored.
3. The signers request an answer within eight weeks. They state no consequence.
4. The company's security officer reports that three of the signers incorporated a firm of their own abroad last week.
5. [CM_director] requests that the Department guarantee all nine claims now. He expects otherwise to lose his best teams.
6. Counsel does not concur in a guarantee of claims that have not been examined. He proposes a board of review, to report in ninety days.
7. This office believes the employees will take a board of review as a refusal.

[CM_us_action]"""),
    "uk": doc("""
LOOSE MINUTE
[CM_uk_ref]
[CM_uk_to]
[CM_company]: MEMORIAL FROM THE STAFF

1. [CM_doc_person] and two other team leaders handed [CM_director] a memorial on Monday. Thirty-four of the staff have signed it.
2. It sets out nine claims which the company has not met. Four are death grants due to widows, the oldest fourteen months old. Five are pensions for wounds. It asks also that the overseas allowance cut last year be restored.
3. An answer is asked for within eight weeks. Nothing is said of what follows if none is given.
4. We understand that three of the signatories registered a company of their own abroad last week.
5. [CM_director] asks that HMG guarantee all nine claims at once. He expects otherwise to lose his best teams.
6. The Treasury will not guarantee claims it has not examined. It proposes a board of inquiry, to report in three months.
7. We think the staff will read an inquiry as a refusal, and recommend the guarantee.

[DATE]
[CM_uk_as]
Assistant Secretary"""),
    "gen": doc("""
MINISTRY OF DEFENCE, Personnel Department
[DATE]
To: the Minister
Subject: [CM_company]. Memorandum from the staff

1. [CM_doc_person] and two other team leaders handed [CM_director] a memorandum on Monday. Thirty-four of the staff have signed it.
2. It lists nine claims the company has not settled. Four are death grants owed to families, the oldest fourteen months old. Five are pensions for wounds. It also asks that the field allowance cut last year be restored.
3. The signatories ask for an answer within eight weeks. They do not say what follows if none is given.
4. The Security Department reports that three of them registered a company of their own abroad last week.
5. [CM_director] asks the Government to guarantee all nine claims at once. He expects to lose his best teams otherwise.
6. The Ministry of Finance will not guarantee claims it has not examined. It proposes a board of inquiry, to report in three months.
7. This Department holds that the staff will read an inquiry as a refusal.

Head of the Personnel Department"""),
}, {1: "Guarantee the nine claims.",
    2: {"us": "Appoint a board of review.", "gen": "Appoint a board of inquiry."},
    3: {"us": "Return the statement without action.", "uk": "Send no answer.", "gen": "Return the memorandum unanswered."}},
    SRC_OWN_FORMS)

# The second course is open only when damaged heavy weapons were left where they can be reached.
selector("hq_stores", [
    (call("fam_us") + " " + check("cm_damage^2 > 0"),
     "The supply officer objects. Damaged heavy weapons stand on a rail siding still in our hands and can be reached for a few days more. He requests sixty days to bring them in before the move."),
    (check("cm_damage^2 > 0"),
     "The stores officer objects. Damaged heavy weapons stand on a rail siding still in our hands and can be reached for a few days more. He asks for sixty days to bring them in before the move."),
    (call("fam_us"), "The supply officer reports that nothing left behind is worth a second trip.")],
    "The stores officer reports that nothing left behind is worth a second journey.")
paper(4, {"us": "Loss of Company Headquarters", "uk": "Loss of Headquarters", "gen": "Loss of Headquarters"}, {
    "us": doc("""
[CM_company]
[DATE]
TO: [CM_us_isa]
SUBJECT: Loss of the company headquarters, [?cm_base.GetName]

1. The headquarters was abandoned at 0540 this date. The road east was cut during the night and the duty officer ordered the move at first light.
2. Evacuated: cryptographic material, personnel records, the payroll and eleven light vehicles. All employees are accounted for.
3. Abandoned: the shops, the fuel point and the heavy spares. The machine tools had not been mounted and could not be loaded in the time available.
4. Development work has stopped. No team can deploy until the company has an office and a communications room.
5. Request authority to reopen at the capital at once, on credit.
6. [CM_hq_stores]
7. The area commander advises that the ground will be retaken this season and that the company should remain in place.

[CM_director]
President"""),
    "uk": doc("""
[CM_company]
[DATE]
To: [CM_uk_pus]
Loss of the headquarters at [?cm_base.GetName]

Sir,
1. I have to report that the headquarters was given up at 0540 today. The road to the east was cut in the night, and the duty officer ordered the move at first light.
2. We brought out the cyphers, the personnel files, the pay ledgers and eleven light vehicles. All staff are accounted for.
3. We left the workshops, the petrol store and the heavy spares. The machine tools were not yet bolted down and could not be lifted in the time.
4. Development work has stopped. No team can go abroad until the company has an office and a signals room.
5. I ask authority to open in the capital at once, on credit.
6. [CM_hq_stores]
7. The District Commander advises that the ground will be retaken within the season and that the company should stay where it is.

[CM_director]
Managing Director"""),
    "gen": doc("""
[CM_company]
[DATE]
To: the Minister of Defence
Subject: Loss of the headquarters at [?cm_base.GetName]

1. The headquarters was given up at 0540 today. The eastern road was cut during the night, and the duty officer ordered the move at first light.
2. Brought out: the cipher material, the personnel files, the pay records and eleven light vehicles. All staff on the strength are accounted for.
3. Left behind: the workshops, the fuel store and the heavy spares. The machine tools were not yet bolted down and could not be lifted in the time.
4. Work on new equipment has stopped. No team can be sent abroad until the company has an office and a signals room again.
5. I ask leave to open at the capital at once, on credit.
6. [CM_hq_stores]
7. The district commander advises that the sector will be retaken within the season, and that the company should wait where it is.

[CM_director]
Director"""),
}, {1: {"us": "Reopen at the capital at once.", "gen": "Open at the capital at once."},
    2: {"us": "Recover the heavy weapons first.", "gen": "Bring in the heavy weapons first."},
    3: {"us": "Remain until the ground is retaken.", "gen": "Wait for the sector to be retaken."}},
    SRC_OWN_FORMS)

paper(5, {"us": "Employees Absent Without Notice", "uk": "Staff Absent Without Notice", "gen": "Staff Absent Without Notice"}, {
    "us": doc("""
[CM_company]
[DATE]
TO: [CM_us_isa]
SUBJECT: Employees absent without notice

1. At muster this morning several senior employees did not answer. Their quarters had been cleared during the night. Their contracts were found on the orderly room table.
2. The lock on the arms room had been forced. The supply sergeant is checking the racks against the property book.
3. By 1200 a broker overseas was offering their services to two of our clients, as a new company under their own management.
4. Each of them had a claim outstanding against this company.
5. I assembled the remaining employees at 1400 and gave my word that arrears will be paid from the next receipts. They heard me out. No further notices have been received.
6. Word has spread. Eleven applicants were at the gate by evening, most of them released by other contractors this year. Request authority to open the personnel office to them.
7. The security officer requests that each be screened before he is shown anything.

[CM_director]
President"""),
    "uk": doc("""
[CM_company]
[DATE]
To: [CM_uk_pus]
Staff absent without notice

Sir,
1. At roll-call this morning several of the senior staff did not answer. Their rooms had been cleared in the night and their contracts were left on the orderly room table.
2. The lock of the armoury had been forced. The storeman is checking the racks against the ledger.
3. By midday a broker abroad was offering their services to two of our clients, as a new company under their own direction.
4. Each of them had a claim outstanding against this company.
5. I saw the remaining staff at 1400 and gave my word that arrears will be met from the next receipts. They heard me out. No one else has given notice.
6. The news has travelled. Eleven applicants were at the gate by evening, most of them discharged by other companies this year. I ask leave to open the recruiting office to them.
7. Our security officer asks that each be vetted before he is shown anything.

[CM_director]
Managing Director"""),
    "gen": doc("""
[CM_company]
[DATE]
To: the Minister of Defence
Subject: Staff absent without notice

1. At roll-call this morning several of the senior staff did not answer. Their quarters had been cleared in the night and their contracts were left on the orderly room table.
2. The lock of the small-arms store had been forced. The storeman is checking the racks against the ledger.
3. By noon a broker abroad was offering their services to two of our clients, as a new company under their own direction.
4. Each of them had a claim outstanding against this company.
5. I assembled the remaining staff at 1400 and gave my word that arrears will be met from the next receipts. They heard me out. No one else has given notice.
6. The news has travelled. Eleven applicants were at the gate by evening, most of them discharged from other companies this year. I ask leave to open the recruiting office to them.
7. The Security Department asks that each be examined before he is shown anything.

[CM_director]
Director"""),
}, {1: {"us": "Open the personnel office.", "gen": "Open the recruiting office."}}, SRC_OWN_FORMS)

paper(6, {"us": "Increase in Authorized Strength", "uk": "Revised Establishment", "gen": "Revised Establishment"}, {
    "us": doc("""
MEMORANDUM FOR: [CM_us_isa]
[DATE]
SUBJECT: [CM_company]. Increase in authorized strength

1. The company applied last quarter for a larger authorized strength. The application has been reviewed and approval is recommended.
2. The audit found [?cm_wins|0] contracts completed, the accounts in order and the instructors qualified as stated.
3. The revised authorization allows [?cm_squad_cap|0] squads and [?cm_staff_cap|0] employees. It places the company in class [?cm_level|0].
4. The budget office concurred on Tuesday, provided that the Government's guarantee is not increased with the strength.
5. The Department of the Army did not concur until last week. It held that the company would draw trained sergeants from the active Army. It withdrew on the written assurance of [CM_director] that no soldier on active duty will be hired.
6. The authorization is attached for signature.

[CM_us_action]"""),
    "uk": doc("""
LOOSE MINUTE
[CM_uk_ref]
[CM_uk_to]
[CM_company]: REVISED ESTABLISHMENT

1. The company applied last quarter for a larger establishment. We have examined the application and recommend it.
2. The auditors find [?cm_wins|0] contracts completed, the accounts in order and the instructors qualified as stated.
3. The revised establishment allows [?cm_squad_cap|0] squads and a staff of [?cm_staff_cap|0], and places the company in class [?cm_level|0].
4. The Treasury agreed on Tuesday, on the understanding that HMG's guarantee does not rise with the establishment.
5. The Adjutant-General objected until last week. He feared that the company would draw trained sergeants out of the Army. He withdrew on the written undertaking of [CM_director] to engage no one still serving.
6. The authority is attached for signature.

[DATE]
[CM_uk_as]
Assistant Secretary"""),
    "gen": doc("""
MINISTRY OF DEFENCE, Organisation Department
[DATE]
To: the Minister
Subject: [CM_company]. Revised establishment

1. The company applied last quarter for a larger establishment. The application has been examined and is recommended.
2. The auditors find [?cm_wins|0] contracts completed, the accounts in order and the instructors qualified as stated.
3. The revised table allows [?cm_squad_cap|0] squads and a staff of [?cm_staff_cap|0]. It places the company in class [?cm_level|0].
4. The Ministry of Finance agreed on Tuesday, on condition that the State's guarantee is not raised with the establishment.
5. The General Staff objected until last week. It feared that the company would draw trained sergeants out of the army. It withdrew on the written undertaking of [CM_director] to engage no one still with the colours.
6. The order is attached for signature.

Head of the Organisation Department"""),
}, {1: {"us": "Sign the authorization.", "uk": "Sign the authority.", "gen": "Sign the order."}}, SRC_OWN_FORMS)

# Who holds the contract for a formation in the field, as the employer's papers name him.
selector("contractor", [(check("cm_vendor > 0"), "[CM_hdr_firm]"),
                        ("has_variable = cm_provider", "the company of [?cm_provider.GetNameDef]")], "the contractor")
paper(7, {"us": "Thirty Days Remaining", "uk": "Thirty Days to Run", "gen": "Thirty Days to Run"}, {
    "us": doc("""
MEMORANDUM FOR: [CM_us_isa]
[DATE]
SUBJECT: Contract formation. Thirty days remaining

1. The contract with [CM_contractor] for the [CM_package] formation expires in thirty days. Its commander requests written instructions this week. His agreements with his own officers expire the same day.
2. A further term of [?cm_term|0] days will cost $[?cm_quote|0]M, one quarter payable on signature.
3. The theater commander requests that the formation be retained. It holds a sector of his line, and he has no unit to put there before the next replacements are trained.
4. The budget office recommends against. Funds were appropriated for one term, and a second will be taken in Congress and abroad as a standing arrangement.
5. The commander adds that three of his company commanders hold other offers and will not wait beyond the week.
6. Absent instructions, the formation withdraws on the last day and the sector passes to our own units.

[CM_us_action]"""),
    "uk": doc("""
LOOSE MINUTE
[CM_uk_ref]
[CM_uk_to]
CONTRACT FORMATION: THIRTY DAYS TO RUN

1. The contract with [CM_contractor] for the [CM_package] formation ends in thirty days. Its commander asks for written instructions this week, as his own agreements with his officers end on the same day.
2. A further term of [?cm_term|0] days would cost US$[?cm_quote|0]M, a quarter of it on signature.
3. The Commander-in-Chief asks that the formation be kept. It holds a sector of his line, and he has nothing to put there until the next drafts are trained.
4. The Treasury is opposed. The money was voted for one term, and a second will be taken in the House and abroad as a standing arrangement.
5. The commander adds that three of his company commanders hold other offers and will not wait beyond the week.
6. If no instruction is given, the formation marches out on the last day and the sector passes to our own units.

[DATE]
[CM_uk_as]
Assistant Secretary"""),
    "gen": doc("""
GENERAL STAFF, Operations Department
[DATE]
To: the Minister of Defence
Subject: Contract formation. Thirty days to run

1. The contract with [CM_contractor] for the [CM_package] formation ends in thirty days. Its commander asks for written instructions this week. His own agreements with his officers end on the same day.
2. A further term of [?cm_term|0] days costs $[?cm_quote|0]M, a quarter of it payable on signature.
3. The front command asks that the formation be kept. It holds a sector of the line with it and has no unit to put there before the next draft is trained.
4. The Ministry of Finance is against. The money was voted for one term, and a second will be taken at home and abroad for a standing arrangement.
5. The commander adds that three of his company commanders hold other offers and will not wait beyond the week.
6. If no instruction is given, the formation marches out on the last day and the sector passes to our own units.

Chief of the Operations Department"""),
}, {1: "Renew for a further term.", 2: {"us": "Let the contract expire.", "gen": "Let the contract run out."}}, SRC_OWN_FORMS)

paper(8, {"us": "Passenger Not on the Manifest", "gen": "Passenger Not on the Lists"}, {
    "us": doc("""
[CM_company]
[DATE]
TO: The President
FROM: Operations
SUBJECT: Passenger not on the manifest

1. The last aircraft landed with one passenger more than the client's manifest shows. He boarded during loading at the strip and was found when the manifest was called on arrival.
2. He gives his trade as diesel mechanic: nineteen years in a railroad shop and four with an army truck company. He kept the generator at the strip running through the last two nights. The loadmaster confirms it.
3. He has no passport. He carries a shop pass and a letter from a mission school.
4. He asks for a job, not for passage. Our shop is short one mechanic.
5. The security officer does not concur. Nothing the man says can be verified, and the client's police may want him. He recommends that his fare be paid and that he be sent on.
6. Operations requests a security interview before any decision.

[CM_us_ops]"""),
    "gen": doc("""
[CM_company], Operations Section
[DATE]
To: the Director
Subject: Passenger not on the lists

1. The last aircraft landed with one passenger more than the client's lists allow. He boarded during loading at the strip and was found when the lists were called on arrival.
2. He gives his trade as diesel fitter, with nineteen years in a railway workshop and four in an army transport company. He kept the generator at the strip running through the last two nights. The loadmaster confirms it.
3. He has no passport. His papers are a workshop pass and a letter from a mission school.
4. He asks for work, not for passage. Our workshop is short of a fitter.
5. The security officer objects. Nothing the man says can be checked, and the client's police may be looking for him. He asks that his fare be paid and that he be sent on.
6. Operations asks for a security interview first and a decision after it.

Head of Operations"""),
}, {1: "Order the security interview.", 2: "Pay his fare and send him on."}, SRC_FORMS_US + SRC_OFFICES_US + [OWN_NOTE])

paper(9, {"us": "Report of Field Test", "gen": "Report on a Field Trial"}, {
    "us": doc("""
[CM_company]
[DATE]
TO: The President
FROM: Operations
SUBJECT: [CM_project]. Field test

1. The test set went out with the last contract and came back with the team. It was in use every working day.
2. It did the job. The team leader's log records 41 deficiencies. Six stopped work for a day or more and are marked in red.
3. The team leader recommends adoption once the six are corrected. He writes that he would not take the old model out again.
4. The shop foreman disagrees. Two of the six are faults of design, not of manufacture. A changed design, in his view, requires a second test.
5. The finance office notes that a second test means a second contract performed at a client's risk, and that the first client was never informed.
6. The design board met Thursday. It sees three courses: keep the design for company use; license it to the Government's arsenals, which pay nothing; or sell the rights abroad for $50M. Licensed or sold, the design is no longer ours to use.

[CM_us_ops]"""),
    "gen": doc("""
[CM_company], Workshops
[DATE]
To: the Director
Subject: [CM_project]. Trial in the field

1. The trial set went out with the last contract and came back with the team. It was in use every working day.
2. It did what was asked of it. The team leader's notebook records 41 faults. Six of them stopped work for a day or more and are marked in red.
3. The team leader recommends adoption once the six are put right. He writes that he would not take the old pattern out again.
4. The workshop foreman disagrees. Two of the six are faults of design and not of manufacture. A changed design, in his view, needs a second trial.
5. The accountant notes that a second trial means a second contract carried out at a client's risk, and that the first client was never told.
6. The design board sat on Thursday. It sees three courses: to keep the pattern for our own squads; to license it to the State's arsenals, which pay nothing; or to sell the rights abroad for $50M. Licensed or sold, the pattern is no longer ours to use.

Workshop Superintendent"""),
}, {1: {"us": "Keep the design for company use.", "gen": "Keep the pattern for our squads."},
    2: {"us": "License it to the Government.", "gen": "License it to the State's arsenals."},
    3: "Sell the rights abroad for $50M.", 4: "File the report."}, SRC_FORMS_US + SRC_OFFICES_US + [OWN_NOTE])

paper(21, {"us": "Size of the Contract Formation", "uk": "Strength of the Formation", "gen": "Strength of the Formation"}, {
    "us": doc("""
MEMORANDUM FOR: [CM_us_isa]
[DATE]
SUBJECT: [CM_job]. Size of the contract formation

1. The Joint Staff requests a formation on contract for [?cm_term|0] days. Risk to the formation is estimated at [?cm_threat|0] in 100. A decision on its size is required.
2. Four sizes are offered. One quarter of the fee is paid on signature and the balance in three installments.
a. Militia. Three battalions. $[?cm_fg1|0]M.
b. Light. Four battalions. $[?cm_fg2|0]M.
c. Mobile. Five battalions, truck-mounted. $[?cm_fg3|0]M.
d. Professional. Six battalions of long-service soldiers. $[?cm_fg4|0]M.
3. The theater commander requests (c) as a minimum. He has twice this year lost ground to an attack that came by road faster than foot infantry could meet it.
4. The budget office can fund (a) or (b) within this year's appropriation. Anything larger requires a supplemental.
5. The formation serves under United States command and counts against Army strength. It leaves if a payment is missed or the capital falls.

[CM_us_action]"""),
    "uk": doc("""
LOOSE MINUTE
[CM_uk_ref]
[CM_uk_ps]
[CM_job]: STRENGTH OF THE FORMATION

1. The Chiefs of Staff ask for a formation on contract for [?cm_term|0] days. We put the risk to it at [?cm_threat|0] in 100. [CM_uk_minister_cap] is asked to settle its strength.
2. Four strengths are offered. A quarter of the fee is paid on signature and the rest in three instalments.
a. Militia. Three battalions. US$[?cm_fg1|0]M.
b. Light. Four battalions. US$[?cm_fg2|0]M.
c. Mobile. Five battalions in lorries. US$[?cm_fg3|0]M.
d. Professional. Six battalions of long-service soldiers. US$[?cm_fg4|0]M.
3. The Commander-in-Chief asks for (c) at the least. He has twice this year lost ground to an attack that came by road faster than marching infantry could meet it.
4. The Treasury can meet (a) or (b) from this year's Vote. Anything more needs a Supplementary Estimate.
5. The formation serves under our command and counts against the strength of the Army. It leaves if a payment is missed or the capital falls.

[DATE]
[CM_uk_as]
Assistant Secretary"""),
    "gen": doc("""
GENERAL STAFF, Organisation Department
[DATE]
To: the Minister of Defence
Subject: [CM_job]. Strength of the formation

1. The General Staff asks for a formation on contract for [?cm_term|0] days. The risk to it is put at [?cm_threat|0] in 100. The Minister is asked to fix its strength.
2. Four strengths are offered. A quarter of the fee is paid on signature and the rest in three parts.
a. Militia. Three battalions. $[?cm_fg1|0]M.
b. Light. Four battalions. $[?cm_fg2|0]M.
c. Mobile. Five battalions in lorries. $[?cm_fg3|0]M.
d. Professional. Six battalions of long-service soldiers. $[?cm_fg4|0]M.
3. The front command asks for (c) at the least. It has twice this year lost ground to an attack that came by road faster than infantry on foot could meet it.
4. The Ministry of Finance can meet (a) or (b) from this year's vote. Anything more needs a supplementary vote.
5. The formation serves under our command and counts against the establishment of the army. It leaves if a payment is missed or the capital falls.

Chief of the Organisation Department"""),
}, {1: "Militia: $[?cm_fg1|0]M.", 2: "Light: $[?cm_fg2|0]M.", 3: "Mobile: $[?cm_fg3|0]M.",
    4: "Professional: $[?cm_fg4|0]M.", 5: "Withdraw the request."}, SRC_OWN_FORMS)

paper(24, {"us": "Invitation to Bid", "uk": "Invitation to Tender", "gen": "Invitation to Tender"}, {
    "us": doc("""
MEMORANDUM FOR: [CM_us_isa]
[DATE]
SUBJECT: [CM_company]. Invitation from [From.GetNameDef]

1. The Ministry of Defense of [From.GetNameDef] cabled this morning. It invites [CM_company], by name, to bid on the following: [From.CM_job], [?From.cm_term|0] days, fee $[?From.cm_quote|0]M.
2. The tender has [?From.cm_days|0] days to run and is closed to all other contractors for that period. If it is not taken up, it lapses.
3. [CM_director] wishes to respond. His operations staff can have a plan ready within the week.
4. The Department of State was not consulted by the other government and has said so. It requests to see any reply before dispatch.
5. The Joint Staff has no objection, provided that no officer on active duty is detailed to the company for the work.
6. The company is not bound until a plan is signed.

[CM_us_action]"""),
    "uk": doc("""
LOOSE MINUTE
[CM_uk_ref]
[CM_uk_ps]
[CM_company]: INVITATION TO TENDER

1. The Ministry of Defence of [From.GetNameDef] telegraphed this morning. It invites [CM_company], by name, to tender for this work: [From.CM_job], [?From.cm_term|0] days, US$[?From.cm_quote|0]M.
2. The tender has [?From.cm_days|0] days to run and is closed to every other contractor for that time. If it is not taken up, it lapses.
3. [CM_director] wishes to answer. His staff can have a plan ready within the week.
4. The [CM_uk_fo] were not consulted by the other side, and say so. They ask to see any reply in draft.
5. The Chiefs of Staff have no objection, provided that no serving officer is lent to the company for the work.
6. Nothing binds the company until a plan is signed.

[DATE]
[CM_uk_as]
Assistant Secretary"""),
    "gen": doc("""
MINISTRY OF DEFENCE, Contracts Department
[DATE]
To: the Minister
Subject: [CM_company]. Invitation from [From.GetNameDef]

1. The Ministry of Defence of [From.GetNameDef] telegraphed this morning. It invites [CM_company], by name, to tender for this work: [From.CM_job], [?From.cm_term|0] days, fee $[?From.cm_quote|0]M.
2. The tender has [?From.cm_days|0] days to run and is closed to every other contractor for that time. If it is not taken up, it lapses.
3. [CM_director] wishes to answer. His operations staff can have a plan ready within the week.
4. The Ministry of Foreign Affairs was not consulted by the other side, and says so. It asks to see any reply before it is sent.
5. The General Staff has no objection, provided that no serving officer is lent to the company for the work.
6. Nothing binds the company until a plan is signed.

Head of the Contracts Department"""),
}, {1: {"us": "Refer it to the company.", "gen": "Pass it to the company."}}, SRC_OWN_FORMS)

paper(25, {"us": "Bid Returned", "gen": "Tender Returned"}, {
    "us": doc("""
[CM_company]
[DATE]
TO: The President
FROM: Operations
SUBJECT: Bid returned

1. The plan signed for the client was returned today unsigned.
2. The client's contracting office gives no reason beyond the printed form. Either another contractor signed ahead of us, or the tender had expired, or part of the team named in the plan was no longer available on the day.
3. The squad was stood down at 1600. No advance had been drawn and no supplies issued. The team leader's hold baggage, already at the airfield, has been brought back.
4. Operations requests that the next tender be answered within its first week.
5. The finance office disagrees. A plan costed in a week is costed badly, and one bad contract loses more than three missed ones.
6. Nothing is owed by either party. The file is closed.

[CM_us_ops]"""),
    "gen": doc("""
[CM_company], Operations Section
[DATE]
To: the Director
Subject: Our tender returned

1. The plan signed for the client was returned today without a signature.
2. The client's contracts office gives no reason beyond the printed form. Either another contractor signed before us, or the thirty days had run, or part of the team named in the plan was no longer free on the day.
3. The squad was stood down at 1600. No advance had been drawn and no stores issued. The team leader's heavy baggage, already at the airfield, has been brought back.
4. Operations asks that the next tender be answered within its first week.
5. The accountant disagrees. A plan costed in a week is costed badly, and one bad contract loses more than three missed ones.
6. Nothing is owed on either side. The file is closed.

Head of Operations"""),
}, {1: "Noted."}, SRC_FORMS_US + SRC_OFFICES_US + [OWN_NOTE])


# --- The four cases: Malaya, Katanga, the Congo, Saudi Arabia ---------------------------------
# Each is read by one country (MAL, KAG, DOC, SAU), so the papers are in that government's own form
# and there is one version. cm_doc_case is the case (cm_case as it stood when the paper was sent: the
# contract's end clears cm_case before a closing paper is read), cm_campaign_stage the contracts completed.

SRC_MALAYA = [
    "R. W. Komer, The Malayan Emergency in Retrospect, RAND R-957-ARPA, February 1972. "
    "https://archive.org/stream/DTIC_AD0748988/DTIC_AD0748988_djvu.txt Supports: the Director of Operations and the "
    "War Council of 1950; special constables, 30,000 at the end of 1949 and 40,000 at the end of 1951; mines and "
    "estates that 'had organized their own local guard forces'",
    "The Conduct of Anti-Terrorist Operations in Malaya, 2nd edition, 1954 (page facsimiles). "
    "https://archive.org/download/1954-uk-conductof-opsin-malaya/page/n54_w900.jpg Supports: the Briggs Plan from "
    "1 June 1950; the State and District War Executive Committees and who sat on them; black roads and 'one armoured "
    "vehicle to every five soft vehicles'; curfew at the discretion of the OCPD",
    "Cheang Fook Hong and Ho Hui Ling, 'Pasukan Polis dalam Memelihara Keselamatan Penduduk di Perak, 1948-1960', SEJARAH: Journal of the Department of History (Universiti Malaya), vol. 29, no. 1, June 2020, pp. 167-169. "
    "https://ijps.um.edu.my/index.php/SEJARAH/article/download/21062/11595/51903 Supports: auxiliary police paid for "
    "by estate and mine owners from 1951; the police escort of 25 May 1951; Operation Inland and the central kitchens",
    "Hansard, House of Commons, 6 April 1950, 'Malaya (Situation)'. "
    "https://api.parliament.uk/historic-hansard/commons/1950/apr/06/malaya-situation Supports: special constables "
    "full-time and auxiliary police 'voluntary and unpaid'; 'What about armoured cars?'",
    "Hansard, written answers, 22 March 1950, 'Anti-Bandit Operations'. "
    "https://api.parliament.uk/historic-hansard/written-answers/1950/mar/22/anti-bandit-operations Supports: the "
    "Director of Operations, 'a new civil post'",
    "Queen's Royal Hussars Museum, citation for the Military Cross of 2Lt J. L. Sutro, 4th Hussars. "
    "https://www.qrhmuseum.com/citation-and-award-for-the-military-cross-mc-2lt-jl-sutro-4h Supports: the ambush on the "
    "Jalong road 'near the 24th milestone', 31 December 1948",
    "(The paper is invented. The committees, the road rules, the places and the guards paid for by estates and mines "
    "are from the sources above. No contract escort of this kind is recorded: the game's contractor stands where the "
    "special and auxiliary police stood. The heading is not from a facsimile.)"]
SRC_KATANGA = [
    "United Nations, Security Council, S/4940, September 1961. "
    "https://digitallibrary.un.org/record/631731/files/S_4940-EN.pdf Supports: resolution 161 of 21 February 1961, "
    "paragraph A-2; Ordinance No. 70 of 24 August 1961; 273 repatriated, 65 waiting and 104 missing by 9 September",
    "United Nations, Security Council, S/4790, 1961. https://digitallibrary.un.org/record/631148/files/S_4790-EN.pdf "
    "Supports: recruiting at Johannesburg and Bulawayo; six-month contracts at 100 to 180 pounds a month; contracts "
    "latterly issued only in Elisabethville",
    "United Nations, Security Council, S/5053/Add.12, 1962. "
    "https://digitallibrary.un.org/record/540502/files/S_5053_Add.12-EN.pdf Supports: the joint commissions' request "
    "for 'lists of all mercenaries in Katanga with details of their location, regiment, and termination pay'; their "
    "visits to Jadotville, Kipushi and Kolwezi in February 1962; Mr. Gardiner's letter of 26 September 1962, 'copies "
    "of the mercenaries' payrolls, signed or initialled by them'",
    "Yearbook of the United Nations 1961, the situation in the Congo. "
    "https://static.un.org/depts/dhl/dag/docs/congo61.pdf Supports: 510 foreign officers and NCOs against 142 "
    "Congolese cadres in June 1961; the Union Miniere and 'the high wages of the mercenaries'",
    "Chambre des representants de Belgique, Enquete parlementaire (Lumumba), DOC 50 0312/007, 2001. "
    "https://www.dekamer.be/FLWB/PDF/50/0312/50K0312007.pdf Supports: the ministers Munongo, Kibwe and Kimba; Joseph "
    "Yav, Secretary of State for National Defence from October 1960",
    "Time, 'World: Who Are the Mercenaries?', 22 December 1961. "
    "https://time.com/archive/6623294/world-who-are-the-mercenaries Supports: about 300 dollars a month, two-thirds of "
    "it paid into a bank in Brussels",
    "(The paper is invented, and so is what Mr. Yav, Mr. Kimba, Mr. Kibwe and Mr. Munongo say in it. The requests of "
    "the United Nations, the offices and the figures are from the sources above; the heading is not from a facsimile.)"]
SRC_CONGO = [
    "Maj. T. P. Odom, Dragon Operations: Hostage Rescues in the Congo, 1964-1965, Leavenworth Papers No. 14, 1988. "
    "https://www.stanleyville.be/arr64/_media/dragon-operations.pdf Supports: Colonel Logiest's Belgian mission; the "
    "hostages; 183 American vehicles delivered to the ANC and out of order by mid-1964; the column of about 100 vehicles",
    "Foreign Relations of the United States, 1964-1968, XXIII, Congo, document 172. "
    "https://history.state.gov/historicaldocuments/frus1964-68v23/d172 Supports: 26 May 1964, 'Mobutu and Adoula had "
    "consistently opposed such encadrement' of foreign officers in ANC line units",
    "The same volume, document 227. https://history.state.gov/historicaldocuments/frus1964-68v23/d227 Supports: "
    "19 August 1964, 4 million dollars asked of the National Bank for three months' pay of 1,000 volunteers",
    "The same volume, document 392. https://history.state.gov/historicaldocuments/frus1964-68v23/d392 Supports: "
    "January 1965, ANC troops 'practically worthless unless led by mercenaries'; the trouble over pay",
    "The same volume, document 456. https://history.state.gov/historicaldocuments/frus1964-68v23/d456 Supports: "
    "General Bobozo named commander-in-chief after 25 November 1965",
    "5 Commando (Democratic Republic of the Congo), Wikipedia (W). "
    "https://en.wikipedia.org/wiki/5_Commando_(Democratic_Republic_of_the_Congo) Supports: six-month contracts; "
    "280 dollars basic pay and 420 danger pay",
    "HistoryNet, 'Mad Mike and his Wild Geese'. https://www.historynet.com/mad-mike-and-his-wild-geese.htm "
    "Supports: recruiting through Salisbury and Johannesburg newspapers; Kamina base",
    "(The paper is invented, and so is what Colonel Logiest and the Commander-in-Chief say in it. Their offices and "
    "known views, the terms of the contracts and the figures are from the sources above; no order to move foreign "
    "officers from command to training is recorded. The heading is not from a facsimile.)"]
SRC_SAUDI = [
    "Col. J. D. Smith, 'Saudi Arabian National Guard Modernization through U.S. Army Project Management', US Army "
    "War College, 25 August 1975. https://web.archive.org/web/2020id_/https://apps.dtic.mil/dtic/tr/fulltext/u2/a019369.pdf "
    "Supports: the memorandum of 19 March 1973; four mechanized infantry battalions and one of artillery; the "
    "battalion of 1,031 with 96 armoured cars; Prince Abdullah's own choice of contractor; the Joint Coordinating "
    "Committee; language and literacy as a contract task and the language laboratory as an extra cost",
    "Congressional Record, 22 February 1975, pp. 3979-82, reprinting the New York Times of 9 February 1975. "
    "https://www.govinfo.gov/content/pkg/GPO-CRECB-1975-pt4/pdf/GPO-CRECB-1975-pt4-1.pdf Supports: Khashm al-An, "
    "'about 15 miles east of Riyadh'",
    "Office of the Secretary of Defense, Historical Office, Secretaries of Defense Historical Series, vol. 8, ch. 10. "
    "https://web.archive.org/web/2024/https://history.defense.gov/Portals/70/Documents/secretaryofdefense/OSDSeries_Vol8_Chapter10.pdf "
    "Supports: the report of 1976 that the Guard was 'plagued by the almost total illiteracy rate of the Bedouins'",
    "Declassified UK, on the British Military Mission to the Saudi Arabian National Guard. "
    "https://www.declassifieduk.org/?p=232 Supports: the mission, established in 1964",
    "(The paper is invented, and so is what the members of the Committee say in it. The programme, its offices, the "
    "site and the figures are from the sources above; the pace of the hand-over to Saudi instructors is not recorded. "
    "The heading is not from a facsimile.)"]


def by_case(name, rows, default="-"):
    """A scripted text picked by the case: rows are (case, further condition or None, text)."""
    return selector(name, [(check(f"cm_doc_case = {case}") + (" " + more if more else ""), text)
                           for case, more, text in rows], default)


# Perak before the Briggs Plan of 1 June 1950 had no War Executive Committee and Malaya no Director of Operations.
BRIGGS = "date < 1950.6.1"
by_case("case_head", [
    (1, BRIGGS, "FEDERATION OF MALAYA\\nOffice of the British Adviser, Perak"),
    (1, None, "FEDERATION OF MALAYA\\nPerak State War Executive Committee"),
    (2, None, "STATE OF KATANGA\\nSecretariat of State for National Defence"),
    (3, None, "ARMEE NATIONALE CONGOLAISE\\nHeadquarters"),
    (4, None, "SAUDI ARABIAN NATIONAL GUARD\\nJoint Coordinating Committee")], "MINISTRY OF DEFENCE")
by_case("case_place", [(1, None, "Ipoh"), (2, None, "Elisabethville"),
                       (3, None, "[Root.Capital.GetCapitalVictoryPointName]"), (4, None, "Riyadh")], "The capital")
by_case("case_to", [(1, BRIGGS, "the Chief Secretary"), (1, None, "the Director of Operations"),
                    (2, None, "the President"), (3, None, "the Prime Minister"),
                    (4, None, "His Royal Highness the Commander")], "the Minister")
by_case("case_sign", [(1, BRIGGS, "British Adviser"), (1, None, "Secretary to the Committee"),
                      (2, None, "J. YAV\\nSecretary of State for National Defence"),
                      (3, None, "Chief of Staff"), (4, None, "Secretary to the Committee")], "Head of Department")
by_case("case_title", [(1, None, "Estate Roads in Perak"), (2, None, "Foreign Cadres for the Gendarmerie"),
                       (3, None, "The Rebellion in the East"), (4, None, "Training of the National Guard")],
        "Request for a Contract")


def stage(n):
    return check(f"cm_campaign_stage = {n}")


# What is asked at each stage: three numbered paragraphs. The kinds of work are set in cwic_merc_campaigns.
by_case("case_note", [
    (1, stage(0),
     "1. The managers of the Sungei Siput estates and the Kinta mines came before us on Tuesday. On the Lintang and Jalong roads nothing moves after dark, and latex and tin ore stand at the factories for want of an escort to the railway at Ipoh.\\n"
     "2. The rule for a black road is one armoured vehicle to every five others. The police have armoured vehicles for one convoy a day in the whole district, and the battalion will lend none.\\n"
     "3. The managers offer to bear half the cost of a contract escort. The Commissioner of Police objects to any armed party on the roads that is not under his orders."),
    (1, stage(1),
     "1. Since the convoys began to run, lorry drivers have made three tracks of their own through the estates to avoid the mined stretch of the Jalong road. The District Officer will pass no more convoys over ground that nobody has walked.\\n"
     "2. The battalion can spare no patrols before the next food-denial operation. We ask for a contract reconnaissance party to walk the tracks and the jungle edge above them.\\n"
     "3. Special Branch asks that anything found of the communists' camps come to it first and to nobody else."),
    (1, stage(2),
     "1. The outlying estate lines above Chemor are being closed and their labour moved inside the wire of the new villages. Eleven managers' and conductors' families and the staff of two mines are still on the upper roads.\\n"
     "2. The next heavy rains will close those roads. The police have no transport for them and no escort to spare from the villages.\\n"
     "3. We ask for a contract party with armoured transport to bring them in. The planters ask that the estate books and the pay safes come out by the same lorries."),
    (2, stage(0),
     "1. The Gendarmerie is to be brought to full strength this year. It has Katangese cadres for a fraction of its companies and no staff trained above the battalion.\\n"
     "2. Belgium will lend no more regular officers, and those here are to be withdrawn under the resolution of the Security Council.\\n"
     "3. Recruiting offices can be opened in Johannesburg and Bulawayo and officers engaged for six months at 100 to 180 pounds a month. Every arrival at Luano will be noted by the United Nations."),
    (2, stage(1) + " " + check("cm_job = 11"),
     "1. The Gendarmerie has no reserve behind Jadotville and Kolwezi. If the mines and the railway are lost, the State has no revenue.\\n"
     "2. The staff asks for a mobile formation on contract, to stand behind the two towns.\\n"
     "3. The contractors' agents will embark nobody until the fee is lodged in Brussels in Belgian francs. The Minister of Finance, Mr. Kibwe, can find it only from the advance of the Union Miniere."),
    (2, stage(1),
     "1. The advisers of the first contract leave at the end of their term. The battalions they staffed will be back under their sergeants within the month.\\n"
     "2. Belgium has again refused regular officers. This Secretariat asks for a second contract on the terms of the first.\\n"
     "3. The Minister of Finance, Mr. Kibwe, asks that the contracts be signed this time in Elisabethville only, so that no copy can be found abroad."),
    (2, stage(2),
     "1. The families of foreign officers and of the Union Miniere's staff are still at Kipushi and Kolwezi. The road to the Rhodesian frontier may not stay open.\\n"
     "2. The Gendarmerie can spare neither lorries nor an escort. A contractor's party with aircraft could bring them out.\\n"
     "3. The Minister of the Interior, Mr. Munongo, objects. In his view an evacuation tells the whole province that the State expects to fall."),
    (3, stage(0),
     "1. The rebellion holds the east, and the garrisons sent against it have given up their posts. The General Staff does not expect the ANC to retake the ground this year under its own officers.\\n"
     "2. It asks for a column of foreign volunteers on contract, under our command, to lead the advance from Kamina.\\n"
     "3. Volunteers can be had through the newspapers of Johannesburg and Salisbury on six-month contracts. Their pay must be found in dollars by the National Bank: about 4 million for a thousand of them for three months."),
    (3, stage(1),
     "1. A mission hospital and two stations beyond the river have sent lists by radio: doctors, nuns and planters' families. The rebels have declared the Europeans in their area hostages.\\n"
     "2. The nearest airstrip can take a transport aircraft for a few days more. The ANC has neither aircraft nor crews for it.\\n"
     "3. A contractor could fly them out. The General Staff notes that every aircraft so used is one fewer for the column."),
    (3, stage(2),
     "1. Lorries, jeeps and armoured cars stand abandoned along the roads of the east. Of 183 vehicles the United States delivered to the ANC, not one is running.\\n"
     "2. The ordnance service asks for a contractor's recovery party with its own escort, to bring in what can be towed before the rains. The contractor would keep a share of what he recovers.\\n"
     "3. Colonel Logiest, for the Belgian mission, holds that the vehicles will be abandoned again unless ANC drivers and fitters are trained first."),
    (4, stage(0),
     "1. Under the memorandum of 19 March 1973 the Guard is to form four mechanized infantry battalions and one of artillery. Each needs 1,031 trained soldiers and the crews of 96 armoured cars. The Guard has instructors for none of it.\\n"
     "2. The American Project Manager's board has ranked the bidders. The Committee notes that the choice of contractor rests with Your Royal Highness and not with the board.\\n"
     "3. The first intake would begin at Khashm al-An, east of Riyadh. Most recruits cannot read, and the Committee asks that the contract provide a school of language and letters before any weapon training."),
    (4, stage(1),
     "1. The first intake has passed out at Khashm al-An. The contractor asks for a second intake, permanent classrooms and a firing range.\\n"
     "2. The Chief of the Staff asks that a Saudi officer stand beside the contractor's instructor in every class from the first day, and take the class himself before the course ends.\\n"
     "3. The contractor objects that this doubles the length of each course. The language laboratory, which was not in the first contract, has already been charged as an extra."),
    (4, stage(2),
     "1. Two intakes have passed out. The third and last is to be taught by Saudi instructors trained in the first two, with the contractor's staff as examiners only.\\n"
     "2. The Project Manager doubts that there are Saudi instructors enough for the armoured car and artillery courses, and asks that the contractor keep those two.\\n"
     "3. The British advisory mission holds that they are ready, and that the Guard will not know until it is tried.")],
    "1. The staff asks for work to be done on contract.\\n2. It has neither the units nor the time to do it with its own.\\n3. The finance department asks that the price be fixed before any contractor is approached.")

paper(11, "[CM_case_title]", doc("""
[CM_case_head]
[CM_case_place], [DATE]
To: [CM_case_to]

[CM_case_note]
4. The work would be: [CM_job], [?cm_term|0] days. Contractors quote $[?cm_quote|0]M.

[CM_case_sign]"""),
      {1: "See the contractors' bids.", 2: "Put the work to open tender.", 3: "Do it with our own forces."},
      SRC_MALAYA[:-1] + SRC_KATANGA[:-1] + SRC_CONGO[:-1] + SRC_SAUDI[:-1] +
      ["(The papers are invented, one for each country and stage. What the named ministers and officers say in them is "
       "invented; the offices, places, terms and figures are from the sources above. The headings are not from "
       "facsimiles, and no contract escort is recorded for Malaya.)"])

paper(12, "End of the Contracts", doc("""
[CM_case_head]
[CM_case_place], [DATE]
To: [CM_case_to]

1. The third contract was completed this week. The contractor's last party hands in its stores on Friday and asks for its release.
2. Over three contracts the contractor has done work for which we had neither trained staff nor time. His instructors now know our units and our ground better than any who could be engaged in their place.
3. He offers to leave a small party of them on our own pay, to set down what was learned and to teach it in our schools.
4. The staff asks that the offer be taken. It has no instructors of its own in these subjects.
5. The finance department objects. A contract was preferred because it ends, and a party once kept is not easily sent home.
6. If they are released, others will engage them within the month.

[CM_case_sign]"""),
      {1: "Keep a party of instructors.", 2: "Release them all."}, [GEN_NOTE])

selector("c13_incident", [
    (stage(2), "The reconnaissance party reports that the labour lines on four outlying estates have had no rice lorry and no mail for three weeks. At two of them the tappers said that collectors come for subscriptions after dark."),
    (stage(3), "The last families were brought in on Thursday. The labour of the closed estates, now inside the wire, has had no pay and no mail since the move, and the managers ask for one more run to the old offices for the books and the cash.")],
    "A driver of the contract escort handed in a list on Saturday of eleven estate lines above Chemor which the convoys pass without stopping. At three of them he was asked when the mail and the rice would come.")
paper(13, "Rice, Mail and the Road Block", doc("""
[CM_case_head]
Ipoh, [DATE]
To: [CM_case_to]
Subject: Use of the armoured vehicles

1. [CM_c13_incident]
2. The District Officer asks that the armoured vehicles go back up the road this week with rice, medical stores and mail. He holds that an estate which sees no Government vehicle in a month pays its subscription to the other side.
3. The Officer Commanding Police District wants the same vehicles at the road block at the 24th mile of the Jalong road, where every lorry is searched for food. He holds that the gangs above the block are fed from the estates and will come out when they are hungry.
4. There are vehicles for one task and not for both. The battalion commander will lend none of his.
5. We could not agree, and refer the question.

[CM_case_sign]"""),
      {1: "Send the vehicles up with rice and mail.", 2: "Keep them at the road block."}, SRC_MALAYA)

selector("c14_incident", [
    (stage(2), "The joint commission visited Jadotville and Kipushi on Friday. At each it asked the paymaster for the pay sheets of the foreign volunteers. Both refused and telephoned this Secretariat."),
    (stage(3), "The United Nations now say that they hold copies of pay sheets signed or initialled by the volunteers themselves. They ask that the ledger be produced so that the two can be compared.")],
    "The representative of the United Nations wrote on Monday under the resolution of the Security Council. He asks for a list of every foreign officer and volunteer with the Gendarmerie, with his unit, his station and his pay.")
paper(14, "The Volunteers' Pay Ledger", doc("""
STATE OF KATANGA
Secretariat of State for National Defence
Elisabethville, [DATE]
To: the President
Subject: The pay ledger of the foreign volunteers

1. [CM_c14_incident]
2. The ledger is kept at the Ministry of Finance. It gives each volunteer's name, his contract, his pay in francs, his danger money and the bank in Brussels to which the greater part is sent.
3. The Minister of Foreign Affairs, Mr. Kimba, advises that it be shown. A refusal will be in New York within the week and will be read to the Security Council as proof that its resolution is defied.
4. I advise against. Every name in it is one the United Nations may arrest and deport. The Gendarmerie still has more foreign officers and NCOs than Katangese.
5. The volunteers have been told nothing. Their own complaint is of pay in arrears, which the ledger would also show.

J. YAV
Secretary of State for National Defence"""),
      {1: "Show the ledger to the United Nations.", 2: "Refuse, and keep the volunteers."}, SRC_KATANGA)

# The Commander-in-Chief of the ANC: General Mobutu until the coup of 25 November 1965, then General Bobozo.
selector("c15_cinc", [("date < 1965.11.25",
                       "The Commander-in-Chief, General Mobutu, supports Colonel Logiest. He has opposed foreign officers in the line companies of the ANC since before the rebellion.")],
         "The Commander-in-Chief, General Bobozo, supports Colonel Logiest.")
selector("c15_incident", [
    (stage(2), "The aircraft brought out the last of the mission people on Tuesday. The ANC platoon detailed to hold the airstrip left it in the night, and the contractor's officers held it themselves until the last aircraft was off."),
    (stage(3), "The recovery party has brought in forty-one vehicles from the eastern road. Most had been left by ANC drivers with fuel in the tank and nothing worse than a flat battery.")],
    "The contract column reached its objective on Thursday, six days early. The ANC companies behind it came up two days later and would go no further without it.")
paper(15, "The Foreign Officers of the Column", doc("""
ARMEE NATIONALE CONGOLAISE
Headquarters
[Root.Capital.GetCapitalVictoryPointName], [DATE]
To: the Prime Minister
Subject: The foreign officers of the contract column

1. [CM_c15_incident]
2. The contractor asks that his officers go back to the head of the column for the next advance. He holds that the ANC companies will not move without them.
3. Colonel Logiest, for the Belgian mission, asks instead for twelve of them for three months, to train Congolese platoon commanders at Kamina. He holds that an army led by hired foreigners must be rebuilt each time a contract ends.
4. [CM_c15_cinc]
5. The volunteers are on six-month contracts at 280 dollars a month, with 420 more as danger pay. An instructor draws no danger pay, and several have said they will not renew without it.

Chief of Staff"""),
      {1: "Detail twelve to train Congolese officers.", 2: "Send them back to the head of the column."}, SRC_CONGO)

selector("c16_incident", [
    (stage(2), "The second intake finished its field examination this week. Of its 31 classes, 12 were taught by Saudi instructors alone. The examiners passed all twelve."),
    (stage(3), "The last intake passed out on Thursday. Its artillery course was the first to be taught with no interpreter in the room.")],
    "The first battalion fired its qualifying exercise at Khashm al-An on Wednesday before the Committee. The platoon commanders gave their orders in Arabic from notebooks written during the course. The contractor's instructors stood behind the firing line and said nothing.")
paper(16, "Who Teaches the Next Course", doc("""
SAUDI ARABIAN NATIONAL GUARD
Joint Coordinating Committee
Riyadh, [DATE]
To: His Royal Highness the Commander
Subject: Instructors for the next course

1. [CM_c16_incident]
2. The Chief of the Staff asks that the next course be given wholly by Saudi instructors, and that the contractor's staff withdraw to the examining board.
3. The American Project Manager advises against. He counts too few Saudi instructors for the armoured car and missile classes, and holds that a course failed costs more than a contractor kept for another year.
4. The finance officer notes that every extension so far has been charged to the Guard as an extra.
5. The Committee is divided and refers the question to Your Royal Highness.

Secretary to the Committee"""),
      {1: "Give the next course to Saudi instructors.", 2: "Keep the contractor's instructors on."}, SRC_SAUDI)


# --- The decisions: two to four sentences from the file ---------------------------------------

# What the order decision of each kind of work says (the order of JOBS). The terms follow it.
JOB_NOTES = [
    "The army asks for contract instructors for one course of sixty days. The last course lost eleven of its fourteen instructors to postings overseas. " + BROCHURES,
    "The engineers ask for a guard on the repair sites in one of our states. Their crews were fired on twice last month and will not go back without one.",
    "The quartermaster asks for an escort for the supply columns. Two were ambushed on the same road, and the drivers have refused the next.",
    "The ordnance service reports vehicles and guns left in the field. It asks for a recovery party, which would keep a share of what it brings in.",
    "A list has come in of people we cannot reach ourselves. The air staff has no aircraft to spare and asks that the lift be hired.",
    "The planning staff asks for a survey of ground it means to work in. Its own maps are twenty years old.",
    "The general staff asks for foreign staff officers on loan for one planning term of ninety days. Its own are at the front.",
    "The district command asks for a contract detachment that knows this kind of war, to work beside its own battalions for sixty days.",
    "The relief commissioner reports eighteen days of stocks at the distribution points. He asks for hired vehicles and aircraft to move the rest.",
    "The general staff reports the front short of infantry and the next draft five months from ready. It asks for a hired formation for 180 days, under our own command.",
    "The front command has no reserve behind a threatened sector. It asks for a hired mobile formation to hold there for ninety days.",
    "One of the services asks for work abroad that is not to be traced to us. The paper is short and names no one.",
]
DECISIONS = {
    "CM_charter": ("Charter a Military Company",
                   "A paper from the legal branch proposes a state-backed military company, with six staff, two "
                   "squads and an office in [Root.Capital.GetCapitalVictoryPointName]. It cites " + PRECEDENT + " throughout."),
    "CM_answer": ("Answer the Tender of [From.GetNameDef]",
                  "A telegram from [From.GetNameDef]: its government wants [From.CM_job] for [?From.cm_term|0] days "
                  "and will pay $[?From.cm_quote|0]M. Operations asks leave to draw up a plan."),
    "CM_subsidy": ("Vote a Subsidy",
                   "The company's comptroller asks for $10M. His letter encloses the bank statement and the wage "
                   "bill to the end of the quarter."),
    "CM_security": ("Order a Security Review",
                    "Two reporters have used the same phrase from a closed file. Security wants to interview "
                    "everyone who signed for it."),
}

DECISIONS.update({
    "CM_invite": ("Offer the Tender to [From.GetNameDef]",
                  "The tender is on the board and no contractor has signed. The Contracts Department proposes to "
                  "offer it by name to the company of [From.GetNameDef] and to close it to all others until it lapses. "
                  "The Ministry of Foreign Affairs notes that the other government will know of it the same day."),
    "CM_withdraw": ("Withdraw the Tender",
                    "No contractor has signed. The Ministry of Finance wants the $[?cm_escrow|0]M set aside for it "
                    "released before the accounts close, and the staff that asked for the work has not written again."),
    "CM_terminate": ("End the Contract Early",
                     "The contract has [?cm_days|0] days to run. The legal branch advises that it can be ended today "
                     "on notice alone: instalments already paid stay with the contractor, and the rest of the money "
                     "set aside returns. A formation in the field would march out the same day."),
    "CM_renew": ("Renew the Formation's Contract",
                 "The formation's contract ends within thirty days and its commander asks for instructions. A further "
                 "term of [?cm_term|0] days is paid as the first was: the balance of the old contract at once, and "
                 "the new fee set aside."),
    "CM_quiet_on": ("Place Orders Through Agents",
                    "The Security Department proposes that orders be placed through commercial agents abroad and no "
                    "longer in the Ministry's name. An agent takes $3M on each order and deals only with contractors "
                    "of standing. The Ministry of Foreign Affairs notes that an order placed so, once known, is harder "
                    "to explain than an open one."),
    "CM_quiet_off": ("Place Orders in the Ministry's Name",
                     "The Ministry of Foreign Affairs asks that orders again be placed openly. Twice this year an "
                     "ambassador has been asked about an agent he had been told nothing of."),
    "CM_revive": ("Reopen the Company",
                  "The company was closed when it could no longer work. Its charter stands, its stores are under seal "
                  "and its staff files are in the registry. [CM_director] writes that he can open the office within "
                  "the week."),
    "CM_recall": ("Recall the Squad from [From.GetNameDef]",
                  "The squad in [From.GetNameDef] has [?From.cm_days|0] days of its contract to run. A recall order "
                  "brings it home on the first aircraft. The client keeps what is unpaid, and the report will record "
                  "that the sponsor broke the contract."),
    "CM_dividend": ("Take a Dividend",
                    "The Ministry of Finance asks for $5M of the company's surplus for this year's budget. "
                    "[CM_director] replies that the staff regard the surplus as their bonus fund, and that they know "
                    "to the dollar what is in it."),
    "CM_settlement": ("Settle the Staff's Claims",
                      "The accountant holds unpaid claims for field bonuses and family allowances, and two death "
                      "grants. He can clear them all with $3M from the company's own account."),
    "CM_open_register": ("Open the Company Register",
                         "The register holds the staff files, the state of each squad and the closed report of every "
                         "contract."),
})

# --- Tooltips and fixed texts: short, plain, the effect and nothing else ------------------------

CATEGORIES = {
    "CM_affairs": ("Private Military Affairs",
                   "Military work ordered from contractors. An order goes to a firm on the list, to our own company "
                   "or to open tender. A tender stays open thirty days with its fee set aside."),
    "CM_company": ("The Company",
                   "The military company this government owns: the tenders it answers, its money, its staff's claims "
                   "and its security. The staff files and the closed reports are in the Company Register."),
}
TIPS = {
    "CM_order_tt": "Opens the order paper. Nothing is paid until a contractor is chosen.",
    "CM_invite_tt": "Closes the tender to all but the company of [From.GetNameDef]. Its government is told.",
    "CM_withdraw_tt": "Closes the tender. §G$[?cm_escrow|0]M§! returns to the treasury.",
    "CM_terminate_tt": "Ends the contract today. §G$[?cm_escrow|0]M§! returns to the treasury.",
    "CM_renew_days_tt": "The contract has 30 days or fewer to run.",
    "CM_renew_tt": "[?cm_term|0] more days for §R$[?cm_quote|0]M§!.",
    "CM_quiet_on_tt": "Later orders are §Ydiscreet§!: fee +$3M, contractor's standing 20 or more, risk of exposure +6.",
    "CM_quiet_off_tt": "Later orders are §Ypublic§!.",
    "CM_charter_pp_tt": "§Y25§! political power and $25M (§Y50§! political power where the national economy is "
                        "switched off), and the capital in our hands.",
    "CM_charter_tt": "Opens the founding paper. Political power and money are spent on signature.",
    "CM_revive_tt": "The company works again.",
    "CM_answer_slot_tt": "A contract place is free ([?cm_clients^num|0] of [?cm_slots|0] in use).",
    "CM_answer_loyal_tt": "Loyalty is 20 or more.",
    "CM_answer_tt": "The operations staff draws up a plan for approval.",
    "CM_recall_tt": "Ends the contract with [From.GetNameDef] today. The unpaid §R$[?From.cm_escrow|0]M§! stays "
                    "with the client.",
    "CM_subsidy_tt": "§G$10M§! to the company's account.",
    "CM_dividend_tt": "§G$5M§! to the treasury. Loyalty §R-6§!.",
    "CM_settlement_tt": "§R$3M§! from the company's account. Loyalty §G+10§!, morale §G+5§!.",
    "CM_exposure10_tt": "Exposure is 10 or more.",
    "CM_security_tt": "Exposure §G-10§!.",
    "CM_engage_tt": "The fee is set aside in full and a quarter is paid today. Work starts at once.",
    "CM_tender_tt": "The fee is set aside in full for 30 days. It returns if no contractor signs.",
    "CM_own_tt": "The order goes to our own company. Its staff draws up a plan.",
    "CM_found_cost_tt": "§R$25M§! and §R25§! political power. The company opens at [?cm_site.GetName] with $20M, "
                        "six staff and two squads.",
    "CM_named_tt": "The reserved tender can be answered under the company's decisions.",
    "days_bar": "A tender stays on the board 30 days. A contract runs its full term. A formation in the field can "
                "be renewed in its last 30 days.",
    "rep_bar": "Standing with foreign governments. It rises with each contract completed and falls with each "
               "failure. Discreet orders need 20, covert work 30.",
    "loyalty_bar": "The staff's trust in the government. Below 20 the company answers no tender. An unpaid month "
                   "or a dividend lowers it.",
    "morale_bar": "The state of the staff. Casualties and failures lower it. Pay on time and good quarters raise it.",
    "exposure_bar": "How much is known abroad of the government's part. Each leak adds 15. From 60, a further leak "
                    "becomes a public affair.",
}
# What each form of company changes (the order of CHARTERS).
FORMS = [
    "Loyalty rises faster. Risk of exposure §R+10§! on every contract.",
    "Each contract costs the company §G$1M§! less. An unpaid month costs more loyalty.",
    "Training costs half. Works only for governments of our own kind, our allies and ourselves.",
    "The founders are more experienced. Training costs half and the wage bill is 15% lower.",
    "Risk of exposure §G-10§! on every contract.",
]
RULES = {
    "CM_rule": "Private Military Affairs", "CM_full": "Open International Market",
    "CM_full_desc": "Countries may found military companies of their own, hire firms and answer each other's tenders.",
    "CM_historical": "Historical Contractors Only",
    "CM_historical_desc": "Only firms of the historical record can be hired. No country founds a company of its own "
                          "except through its own content, such as the Kahle Brigade.",
    "CM_disabled": "Disabled",
    "CM_disabled_desc": "No contracts and no companies. Formations already in a country's history remain.",
    "CM_contacts": "Contacts Among Contractors",
    "CM_contacts_desc": "The next contract is quoted $1M lower.",
    "CM_link": "Contacts among contractors for 180 days: new contracts are quoted $1M lower.",
    "CM_bar": "Dismisses hired formations, closes open tenders and ends recruiting for military companies.",
    "CM_volunteer": "Opens the decision to found the Kahle Brigade.",
    "cm_repair_crews": "Contract Repair Crews", "cm_routes": "Escorted Supply Columns",
    "cm_advisers": "Foreign Military Advisers",
    "cm_good_service": "Contract Honourably Completed", "cm_leak_scandal": "Contractor Exposed",
}

# The East German route (create_GDR_communist_mercenary_group). The title is named in docs/mercenaries.md.
DECISIONS["CM_kahle"] = ("Authorize the Kahle Brigade",
                         "The defence staff proposes a brigade of volunteers for service abroad, to carry the name of "
                         "Kahle. The civilian solidarity programme continues beside it under its own direction.")


# --- The company's own business (events 30 to 35) ------------------------------------------------
# The staff proposes and the director chooses: candidates, promotions, a site, a form, a director,
# a squad. These are the company's own papers and two of its ministry's; Britain reads the general
# form, as with papers 8, 9 and 25.

SRC_HOUSE = SRC_FORMS_US + SRC_OFFICES_US + [OWN_NOTE]
LETTERS = "abcd"


def either(name, rows, default=("", ""), more=None):
    """A line with an American and a general reading: rows of (test, American, general). `more` gives another
    family its own reading of some rows: a list as long as the rows, None where the general reading serves."""
    out = []
    for k, (test, us, gen) in enumerate(rows):
        if us != gen:
            out.append((call("fam_us") + " " + test, us))
        for family, readings in (more or {}).items():
            assert family in FAMILIES and len(readings) == len(rows), (name, family)
            if readings[k] and readings[k] != gen:
                out.append((call("fam_" + family) + " " + test, readings[k]))
        out.append((test, gen))
    if default[0] != default[1]:
        out.append((call("fam_us"), default[0]))
    return selector(name, out, default[1])


# Where a candidate comes from, as the board's paper says it (the order of words.SOURCE).
CAME = ["Regular soldier, time expired.", "Volunteer; no service of this kind.",
        "Came over from the other side; to be examined.", "Brought out on our last evacuation; to be examined.",
        "On transfer from the army.", "Sent to us by the service; to be examined.", "Left another company this year."]
for _k in (1, 2, 3):
    _i = _k - 1
    _letter = LETTERS[_i]
    selector(f"c{_k}_place", [(check(f"cm_c_origin^{_i} = {_pool}"), f"[{_tag}.GetName]")
                              for _pool, (_tag, *_rest) in seq(POOLS)])
    choices(f"c{_k}_came", f"cm_c_src^{_i}", CAME)
    choices(f"c{_k}_trait", f"cm_c_dept^{_i}", TRAITS)
    choices(f"c{_k}_grade", f"cm_c_top^{_i}", list("EDCBAS"))
    either(f"c{_k}_line", [(check(f"cm_c_open^{_i} = 1"),
                            f"\\n{_letter}. [CM_c{_k}_person], [?cm_c_age^{_i}|0], [CM_c{_k}_place]. [CM_c{_k}_came] "
                            f"[CM_c{_k}_trait], grade [CM_c{_k}_grade].",
                            f"\\n{_letter}. [CM_c{_k}_person], [?cm_c_age^{_i}|0], [CM_c{_k}_place]. [CM_c{_k}_came] "
                            f"[CM_c{_k}_trait], grade [CM_c{_k}_grade].")],
           (f"\\n{_letter}. Hired this month.", f"\\n{_letter}. Engaged this month."))
# What else the board minuted. The draw that places the second candidate picks the line, so the
# same minute does not come back with every sitting.
BOARD_NOTE = by_number("board_note", "cm_c_r", [
    "The medical officer failed four others on eyesight. He asks that the board stop sending him applicants over forty.",
    "The paymaster reports that two of last quarter's engagements left within the month and kept their advance. He asks that the advance be halved.",
    "The security officer was not shown the application forms before the interviews. He asks that no letter of engagement go out until he has read all three.",
    "Operations had asked for six. The board found three it would put its name to and declines to make up the number.",
    "The interpreter was absent on Tuesday. One interview was held through the candidate's own companion, which the security officer has minuted as irregular.",
], "The board has nothing further to report.")

paper(30, {"us": "Applicants for Employment", "gen": "Candidates for Engagement"}, {
    "us": doc("""
[CM_company]
[DATE]
TO: The President
FROM: Personnel
SUBJECT: Applicants for employment

1. The hiring board met Tuesday. Strength is [?cm_staff|0] against [?cm_staff_cap|0] authorized. Three applicants remain after interview.[CM_c1_line][CM_c2_line][CM_c3_line]
2. [CM_board_note]
3. Each hire costs $[?cm_tuition|0]M from company funds: travel, equipment and a quarter's pay in advance. An applicant marked for examination is held from all duty and all files for two months.
4. The applications return to the file room in thirty days. The board sees no new applicants before then.

Personnel Manager"""),
    "gen": doc("""
[CM_company], Staff Office
[DATE]
To: the Director
Subject: Candidates for engagement

1. The board sat on Tuesday. The staff stands at [?cm_staff|0] against an establishment of [?cm_staff_cap|0]. Three candidates remain after the interviews.[CM_c1_line][CM_c2_line][CM_c3_line]
2. [CM_board_note]
3. An engagement costs $[?cm_tuition|0]M from the company's account: the passage, the kit and a quarter's pay in advance. A candidate marked for examination sees no work and no papers for two months.
4. The files return to the registry in thirty days. The board hears no new candidates before then.

Staff Officer"""),
}, {1: {"us": "Hire [CM_c1_person].", "gen": "Engage [CM_c1_person]."},
    2: {"us": "Hire [CM_c2_person].", "gen": "Engage [CM_c2_person]."},
    3: {"us": "Hire [CM_c3_person].", "gen": "Engage [CM_c3_person]."},
    4: {"us": "Hire no one this month.", "gen": "Engage no one this month."}}, SRC_HOUSE)

for _k in (1, 2, 3, 4):
    _letter = LETTERS[_k - 1]
    choices(f"pr{_k}_grade", f"cm_prg{_k}", list("EDCBAS"))
    selector(f"pr{_k}_line", [(check(f"cm_pr{_k} > -1"),
                               f"\\n{_letter}. [CM_pr{_k}_person], [CM_pr{_k}_task], grade [CM_pr{_k}_grade]; "
                               f"tours completed: [?cm_duty^cm_pr{_k}|0].")], "")

paper(31, {"us": "Recommendations for Promotion", "gen": "Promotion Board"}, {
    "us": doc("""
[CM_company]
[DATE]
TO: The President
FROM: Operations
SUBJECT: Recommendations for promotion

1. The board has reviewed the reports on the last contracts. It recommends the employees below. Each has completed a tour since his last promotion and is present for duty today.[CM_pr1_line][CM_pr2_line][CM_pr3_line][CM_pr4_line]
2. A promotion raises an employee one grade in the department he serves. It costs the company $2M: the difference in pay to the end of his contract, payable at once under the personnel manual.
3. The finance office asks that no more than one promotion be made in a quarter.
4. This office does not concur. The last instructor passed over took his certificate to a competitor within the month, and the client he had trained followed him there.

[CM_us_ops]"""),
    "gen": doc("""
[CM_company], Staff Office
[DATE]
To: the Director
Subject: Promotion board

1. The board has read the reports on the last contracts. It puts forward the members of staff below. Each has completed a tour since his last step and is at the compound today.[CM_pr1_line][CM_pr2_line][CM_pr3_line][CM_pr4_line]
2. A step raises a member of staff one grade in the department he serves. It costs the company $2M: the difference in pay to the end of his engagement, due at once under the staff rules.
3. The accountant asks that no more than one step be given in a quarter.
4. The head of Operations does not agree. The last instructor to be passed over took his certificate to a competitor within the month, and the client he had trained went there after him.

Staff Officer"""),
}, {1: "Promote [CM_pr1_person].", 2: "Promote [CM_pr2_person].", 3: "Promote [CM_pr3_person].",
    4: "Promote [CM_pr4_person].", 5: "Promote no one."}, SRC_HOUSE)

# A site in the survey: its name and what the quartermaster marked against it.
for _k in (1, 2, 3, 4):
    _i = _k - 1
    _found = ""
    for _mark, _array, _words in (("coast", "cm_sv_c", " Coast."), ("ind", "cm_sv_i", " Factories."),
                                  ("air", "cm_sv_a", " Airfield."), ("far", "cm_sv_r", " Poor roads.")):
        _found += selector(f"sv{_k}_{_mark}", [(check(f"{_array}^{_i} = 1"), _words)], "")
    # With no site to offer, the first line says so.
    selector(f"sv{_k}_line", [(check(f"cm_sv^num > {_i}"), f"\\n{LETTERS[_i]}. [?cm_sv{_k}.GetName].{_found}")],
             "\\nNOTE. The State holds no other district in which a lease could be had." if _k == 1 else "")

paper(32, {"us": "Relocation of Company Headquarters", "gen": "Sites for the Headquarters"}, {
    "us": doc("""
[CM_company]
[DATE]
TO: The President
FROM: Operations
SUBJECT: Relocation of headquarters

1. Headquarters is at [?cm_base.GetName]. As directed, the supply officer and the construction foreman inspected the sites the Government would lease to us.[CM_sv1_line][CM_sv2_line][CM_sv3_line][CM_sv4_line]
2. A site on the coast saves $1M on every contract. Factories near take $1M off each repair and shorten shop work. An airfield takes a point off the risk of wounds. Poor roads add $1M to each contract and each month's payroll and take a point off the risk of exposure.
3. A move costs $5M. For thirty days the company has no office: it can build nothing, buy nothing and sign no contract. Squads already deployed are not affected.
4. The construction foreman opposes any move. The supply officer replies that he was not consulted when the present site was chosen.

[CM_us_ops]"""),
    "gen": doc("""
[CM_company], Operations
[DATE]
To: the Director
Subject: Sites for the headquarters

1. The headquarters is at [?cm_base.GetName]. On your instruction the quartermaster and the works foreman have been over the sites the State would lease to us.[CM_sv1_line][CM_sv2_line][CM_sv3_line][CM_sv4_line]
2. A site on the coast saves $1M on every contract. Factories near take $1M off each repair and shorten workshop tasks. An airfield takes a point off the risk of wounds. Poor roads add $1M to each contract and each month's wages and take a point off the risk of exposure.
3. A move costs $5M. For thirty days the company has no office: it can build nothing, buy nothing and sign no contract. Squads already out are not affected.
4. The works foreman is against any move. The quartermaster answers that nobody asked his opinion when the present site was chosen.

Head of Operations"""),
}, {1: "Move to [?cm_sv1.GetName].", 2: "Move to [?cm_sv2.GetName].", 3: "Move to [?cm_sv3.GetName].",
    4: "Move to [?cm_sv4.GetName].", 5: "Stay where we are."}, SRC_HOUSE)

FORM_NOW = either("form_now", [(check(f"cm_charter = {i}"), us, gen) for i, (us, gen) in seq([
    ("a Government corporation", "a state corporation under this Ministry"),
    ("a private corporation", "a private company with one quiet shareholder"),
    ("a volunteer corps", "a corps of volunteers"),
    ("a veterans' association", "an association of former soldiers"),
    ("a proprietary", "a trading company registered abroad")])], ("a company", "a company"), more={
        # The words of the French and Soviet lists in paper 33 (and in the founding paper, 22).
        "fr": ["a state company under this Ministry", "a societe anonyme with one quiet shareholder", None, None, None],
        "sov": ["a state association under this Ministry", "a joint-stock company with one quiet shareholder",
                "a volunteer corps", "an association of war veterans", None]})

paper(33, {"us": "Reorganization of the Company", "gen": "Change of the Company's Form"}, {
    "us": doc("""
MEMORANDUM FOR: [CM_us_isa]
[DATE]
SUBJECT: [CM_company]. Change of organization

1. The company is organized as [CM_form_now]. Last month's audit found that it pays taxes as one kind of body and draws supplies as another. You asked what a change of form would require.
2. Forms available:
a. Government corporation.
b. Private corporation.
c. Volunteer corps.
d. Veterans' association.
e. Proprietary.
3. Reorganization costs the company $8M in legal fees and filing costs, and every employee signs a new contract. Employees take it badly: after the last two reorganizations in this Department one in ten had left by the end of the quarter.
4. The budget office asks that the form not be changed again for twelve months. The state of incorporation accepts no second filing within a year in any case.
5. [CM_director] has been informed. He asks to hear the decision before his employees do.

[CM_us_action]"""),
    "gen": doc("""
MINISTRY OF DEFENCE, Legal Department
[DATE]
To: the Minister
Subject: [CM_company]. Change of legal form

1. The company is [CM_form_now]. Last month's audit found that it pays tax as one kind of body and draws stores as another. The Minister has asked what a change of form would involve.
2. The forms:
a. a state corporation under this Ministry;
b. a private company with one quiet shareholder;
c. a corps of volunteers;
d. an association of former soldiers;
e. a trading company registered abroad.
3. A change costs the company $8M in fees and stamp duty, and every member of staff signs a new contract. The staff take it badly: after the last two reorganisations under this Ministry one in ten had left by the end of the quarter.
4. The Ministry of Finance asks that the form not be changed again for twelve months. The registrar refuses a second application within the year in any case.
5. [CM_director] has been told. He asks to hear the decision before his staff do.

Head of the Legal Department"""),
}, {1: {"us": "Government corporation.", "gen": "A state corporation."},
    2: {"us": "Private corporation.", "gen": "A private company."},
    3: {"us": "Volunteer corps.", "gen": "A corps of volunteers."},
    4: {"us": "Veterans' association.", "gen": "An association of former soldiers."},
    5: {"us": "Proprietary.", "gen": "A trading company abroad."},
    6: "Leave the form as it is."}, SRC_OWN_FORMS)

# A candidate for director, by the arm he comes from (the order of DEPTS).
ARMS = [("the Infantry School", "the infantry school"), ("the Corps of Engineers", "the engineers"),
        ("Army intelligence", "military intelligence"), ("the Medical Corps", "the medical service"),
        ("the Quartermaster Corps", "the supply service"), ("the Adjutant General's office", "the staff of the adjutant-general")]
for _k in (1, 2, 3):
    either(f"dc{_k}_arm", [(check(f"cm_dc{_k} = {i}"), us, gen) for i, (us, gen) in seq(ARMS)], ("the Army", "the army"),
           more={"fr": [None] * 5 + ["the personnel directorate"], "sov": [None] * 5 + ["the personnel directorate"]})

paper(34, {"us": "Selection of a President for the Company", "gen": "Appointment of a Director"}, {
    "us": doc("""
MEMORANDUM FOR: [CM_us_isa]
[DATE]
SUBJECT: [CM_company]. Selection of a president

1. [CM_director] has headed the company since its last reorganization. You asked for names in case a change is wanted.
2. Three retired officers are willing to serve:
a. [CM_dc1], lately of [CM_dc1_arm];
b. [CM_dc2], lately of [CM_dc2_arm];
c. [CM_dc3], lately of [CM_dc3_arm].
3. A president favors the branch he came from. That department of the company gains by his appointment, and the department the present incumbent favors loses by his departure.
4. A change costs the company $3M: the balance of the incumbent's contract, and the moving expenses and quarters of his successor. Employees have generally welcomed a new man at the head.
5. The Department of the Army asks that no officer on active duty be approached. None of the three is. The Army has nevertheless asked to see this list before you do.

[CM_us_action]"""),
    "gen": doc("""
MINISTRY OF DEFENCE, Organisation Department
[DATE]
To: the Minister
Subject: [CM_company]. Appointment of a director

1. [CM_director] has directed the company since its last reorganisation. The Minister has asked for names in case a change is wanted.
2. Three officers on the retired list are willing to serve:
a. [CM_dc1], lately of [CM_dc1_arm];
b. [CM_dc2], lately of [CM_dc2_arm];
c. [CM_dc3], lately of [CM_dc3_arm].
3. A director favours the arm he came from. That department of the company gains by his appointment, and the department the present director favours loses by his going.
4. A change costs the company $3M: the balance of the present director's contract, and his successor's passage and house. The staff have generally welcomed a new man at the head.
5. The General Staff asks that no serving officer be approached. None of the three is serving. The General Staff has nevertheless asked to see this list before the Minister does.

Head of the Organisation Department"""),
}, {1: "Appoint [CM_dc1].", 2: "Appoint [CM_dc2].", 3: "Appoint [CM_dc3].",
    4: {"us": "Keep the present president.", "gen": "Keep the present director."}}, SRC_OWN_FORMS)

SQ_CASE = either("sq_case", [
    (check("cm_sq_mode = 1"),
     "The company is authorized [?cm_squad_cap|0] squads and has [?cm_srole^num|0]. This office proposes to raise another. "
     "[CM_sq_person] is free and is the best leader on the payroll. He would command it.",
     "The establishment allows [?cm_squad_cap|0] squads and we have [?cm_srole^num|0]. I propose to raise another. "
     "[CM_sq_person] is free and is the best of the staff at command. He would lead it."),
    (check("cm_sq_mode = 2"),
     "The company has all [?cm_squad_cap|0] squads it is authorized, and none can be added. One can change its trade. "
     "Squad [CM_sq_call] ([CM_sq_role]) is at headquarters and has the least experience. This office proposes that squad.",
     "The establishment of [?cm_squad_cap|0] squads is full and none can be added. One can change its trade. "
     "Squad [CM_sq_call] ([CM_sq_role]) is at the compound and has the least experience. I propose that squad.")],
    ("No proposal can be made today. No employee is free to lead a new squad, or every squad is deployed.",
     "No proposal can be made today. No member of staff is free to lead a new squad, or every squad is away on contract."))
SQ_TRADES = either("sq_trades", [
    (check("cm_arm = 1"),
     "The infantry trades are: light infantry, for guarding sites and works; professional infantry, for counterinsurgency "
     "and service in the line; mobile infantry, for convoy escort; special operations, for work that must not be traced.",
     "The infantry trades are: light infantry, for guards on sites and works; professional infantry, for counter-insurgency "
     "and service in the line; mobile infantry, for convoy escort; special operations, for work that must not be traced."),
    (check("cm_arm = 2"),
     "The trades are: an armored detachment, for the defense of a threatened front, which requires the motor pool; "
     "reconnaissance, for surveys of ground; an aviation detachment, which requires the air station.",
     "The trades are: an armoured detachment, for the defence of a threatened front, which needs the motor pool; "
     "reconnaissance, for surveys of ground; an aviation detachment, which needs the air station."),
    (check("cm_arm = 3"),
     "The trades are: military advisers, for training courses and staff work; combat engineers, for the recovery of "
     "equipment; a medical detachment, for evacuations and relief.",
     "The trades are: military advisers, for training courses and staff work; combat engineers, for the recovery of "
     "equipment; a medical detachment, for evacuations and relief.")], ("No trade is in question.", "No trade is in question."))
SQ_TERMS = either("sq_terms", [
    (check("cm_sq_mode = 1"),
     "A new squad costs $5M to recruit, clothe and arm. It starts with almost no experience.",
     "A new squad costs $5M to recruit, clothe and arm. It starts with almost no experience."),
    (check("cm_sq_mode = 2"),
     "The change costs $3M in courses. The squad comes out of them tired and is unfit for a contract for about a month. "
     "It keeps its experience and its citations.",
     "The change costs $3M in courses. The squad comes out of them tired and is unfit for a contract for about a month. "
     "It keeps its experience and its citations.")],
    ("Nothing is asked for today.", "Nothing is asked for today."))

paper(35, {"us": "Organization of the Squads", "gen": "The Squads"}, {
    "us": doc("""
[CM_company]
[DATE]
TO: The President
FROM: Operations
SUBJECT: Organization of the squads

1. [CM_sq_case]
2. [CM_sq_trades]
3. [CM_sq_terms]
4. The supply officer asks that no trade be chosen for which the warehouse holds nothing. He has in mind the reconnaissance squad that drilled for a quarter with borrowed binoculars.
5. This office does not concur. The tenders on the board decide the trade, and supply follows the trade.

[CM_us_ops]"""),
    "gen": doc("""
[CM_company], Operations
[DATE]
To: the Director
Subject: The squads

1. [CM_sq_case]
2. [CM_sq_trades]
3. [CM_sq_terms]
4. The quartermaster asks that no trade be chosen for which the stores hold nothing. He has in mind the reconnaissance squad that drilled for a quarter with borrowed field glasses.
5. I do not agree. The tenders on the board decide the trade, and the stores follow the trade.

Head of Operations"""),
}, dict([(i, {"us": american(name) + ".", "gen": name + "."} if american(name) != name else name + ".")
         for i, name in seq(["Light infantry", "Professional infantry", "Mobile infantry", "An armoured detachment",
                             "Reconnaissance", "Military advisers", "Combat engineers", "An aviation detachment",
                             "A medical detachment", "Special operations"])] +
        [(11, "Leave the squads as they are.")]), SRC_HOUSE)
# The trades of each arm (cm_arm), as the squad paper offers them.
ARMS_OF_SQUADS = {1: (1, 2, 3, 10), 2: (4, 5, 8), 3: (6, 7, 9)}


def named(prefix, origin, first, last):
    """Scripted texts for the name of a person whose file is found through other variables."""
    family_first = [i for i, (tag, *_rest) in seq(POOLS) if tag in FAMILY_FIRST]
    copied(prefix + "_first", "first", [("cm_origin_id^cm_p", origin), ("cm_first^cm_p", first)])
    copied(prefix + "_last", "last", [("cm_origin_id^cm_p", origin), ("cm_last^cm_p", last)])
    selector(prefix + "_person", [("OR = { " + " ".join(check(f"{origin} = {i}") for i in family_first) + " }",
                                   f"[CM_{prefix}_last] [CM_{prefix}_first]")], f"[CM_{prefix}_first] [CM_{prefix}_last]")


def staff_names():
    """Names in the papers and decisions of the company's own business. Run after words.words()."""
    for k in (1, 2, 3):
        named(f"c{k}", f"cm_c_origin^{k - 1}", f"cm_c_first^{k - 1}", f"cm_c_last^{k - 1}")
        copied(f"dc{k}", "director", [("cm_director", f"cm_dc{k}")])
    for k in (1, 2, 3, 4):
        named(f"pr{k}", f"cm_origin_id^cm_pr{k}", f"cm_first^cm_pr{k}", f"cm_last^cm_pr{k}")
        copied(f"pr{k}_task", "task", [("^cm_p", f"^cm_pr{k}")])
    for prefix, held in (("sq", "cm_sq_p"), ("lost", "cm_lost_p"), ("weak", "cm_weak_p")):
        named(prefix, f"cm_origin_id^{held}", f"cm_first^{held}", f"cm_last^{held}")
    copied("weak_trait", "trait", [("^cm_p", "^cm_weak_p")])
    # The squad the staff names: for a change of trade (cm_sq_s), for the training ground (cm_drill_s).
    for prefix, held in (("sq", "cm_sq_s"), ("dr", "cm_drill_s")):
        copied(prefix + "_call", "squad_name", [("cm_s ", held + " ")])
        copied(prefix + "_role", "team", [("^cm_s", "^" + held)])
    copied("fix_kit", "kit", [("cm_kit", "cm_fix_kit")])
    # Works in hand, as the compound's header and the register name them.
    for lane in (0, 1):
        choices(f"work{lane}", f"cm_queue^{lane}", [name for name, _ in FACILITIES], "")


# --- The decisions of the company's own business -------------------------------------------------

DECISIONS.update({
    "CM_board": ("Convene the Recruiting Board",
                 "The staff officer has applications on his table and a staff of [?cm_staff|0] against the "
                 "[?cm_staff_cap|0] allowed. The board sits once in thirty days and puts three names forward."),
    "CM_promotions": ("Convene the Promotion Board",
                      "The reports on the last contracts are in. [CM_pr1_person] has completed a tour since his last "
                      "step and has asked the staff officer, in writing, where he stands."),
    "CM_ransom": ("Buy Back [CM_lost_person]",
                  "[CM_lost_person] did not return from his last contract. A lawyer in a third country writes that he "
                  "can be produced at a frontier post for $4M, and that his principals will not hold the offer open."),
    "CM_discharge": ("Retire [CM_weak_person]",
                     "The establishment is full. The staff officer names [CM_weak_person], [CM_weak_trait], as the "
                     "weakest in his own trade of those at the compound, and asks whether his place is to be freed. "
                     "His file stays in the register."),
    "CM_reform": ("Change the Company's Form",
                  "The auditors report that [CM_company] pays tax as one kind of body and draws stores as another. "
                  "The legal branch has a paper ready on what a change of form would involve."),
    "CM_director": ("Appoint a New Director",
                    "[CM_director] has directed [CM_company] since its last reorganisation. The organisation branch "
                    "keeps a list of retired officers willing to take the post, each from a different arm."),
    "CM_move": ("Move the Headquarters",
                "The headquarters is at [?cm_base.GetName]. The quartermaster and the works foreman have been over "
                "the sites the State would lease, and their report is ready."),
    "CM_drill": ("Send Squad [CM_dr_call] to the Training Ground",
                 "Squad [CM_dr_call] ([CM_dr_role]) has the least experience of the squads at the compound. The chief "
                 "instructor asks for it for a fortnight on the range and the assault course, with ammunition to match."),
    "CM_repair": ("Repair the Damaged [CM_fix_kit]",
                  "The workshop foreman has a damaged lot of [CM_fix_kit] on his floor and an estimate of "
                  "$[?cm_fix_cost|0]M to make it fit for issue. Until it is repaired it counts for nothing in a plan."),
    "CM_rifles": ("Draw Rifles from Army Stocks",
                  "The army's ordnance branch will release a hundred rifles from the reserve against the "
                  "quartermaster's receipt. They make up one lot of small arms and cost the company nothing."),
    "CM_design_1": ("Design Board: Keep the Pattern",
                    "[CM_project] has passed its trial. The head of Operations wants the pattern kept for the "
                    "company's own squads and shown to no one else."),
    "CM_design_2": ("Design Board: License It to the State",
                    "[CM_project] has passed its trial. The State's arsenals ask for the drawings and the sole right to "
                    "build from them. They offer no money. They offer a start on the State's own work of the same kind."),
    "CM_design_3": ("Design Board: Sell the Rights",
                    "[CM_project] has passed its trial. A manufacturer abroad offers $50M for the rights and the "
                    "drawings, on condition that the company builds none for itself."),
})
# The four standing orders on postings (the order of words.POLICY): the title of each and what it means.
POSTINGS = [("Postings: Evenly Across the Departments", "No department is to be preferred."),
            ("Postings: The Squads First", "Where a member of staff could serve as well in two departments, Combat is to have him."),
            ("Postings: The Workshops First", "Where a member of staff could serve as well in two departments, Engineering is to have him."),
            ("Postings: The Office First", "Where a member of staff could serve as well in two departments, Administration is to have him.")]
POSTING_NOTE = ("The staff officer posts each member of staff to the department he serves best and asks for a standing "
                "order to settle the doubtful cases. The present order is: [CM_policy]. ")
# What each arm's decision says after the shared sentence (the order of ARMS_OF_SQUADS).
SQUAD_DECISIONS = [("Squads: Infantry", "The tenders now on the board ask mostly for guards, escorts and infantry for the line."),
                   ("Squads: Armour, Scouts and Air", "An armoured or an aviation squad can be raised only where the compound has a motor pool or an air station."),
                   ("Squads: Advisers and Services", "Training courses, recovery and relief are the steadiest work the company gets.")]
SQUAD_NOTE = ("Operations will put up a proposal: a further squad while the establishment allows one ([?cm_srole^num|0] of "
              "[?cm_squad_cap|0] raised), otherwise a change of trade for a squad at the compound. ")
# The works at the compound (the order of FACILITIES): what the file says, and what a level changes.
BUILD_NOTES = [
    ("The orderly room handles one contract at a time and the duty officer sleeps beside the telephone. Operations asks for more rooms, more lines and a second map table.",
     "One more contract at a time for each level, to four. A second building crew from level 3. The company's class cannot pass this building's level."),
    ("Replacements for the squads sleep in the lecture hut. The staff officer asks for more huts before the next intake.",
     "Squads at the compound recover strength faster."),
    ("The range takes one section at a time and the assault course is a ditch. The chief instructor asks for a proper ground.",
     "A squad sent to the training ground gains more experience."),
    ("The fitters work in the open under a tarpaulin. The workshop foreman asks for a roof, a pit and a lathe.",
     "Programmes are finished sooner."),
    ("The map room holds what the last client left behind. The intelligence officer asks for a room that locks and a clerk who reads the foreign press.",
     "Better odds on every contract."),
    ("The sick bay has four beds and no operating table. The medical officer asks for a theatre before the next contract goes out.",
     "Fewer wounded on every contract. From level 3 the wounded return to duty sooner."),
    ("Stores for each contract are bought in the week it is signed, at that week's prices. The quartermaster asks for sheds so that he can buy ahead.",
     "From level 2 every contract costs the company $1M less."),
    ("Vehicles stand in the yard and are serviced where they stop. The transport officer asks for hard standing, a ramp and a fuel point.",
     "Armoured vehicles can be bought and an armoured squad raised. Less equipment is lost on contract. From level 2 repairs cost $1M less."),
    ("Any aircraft the company bought would stand on another owner's airfield. The air staff asks for a strip, a hangar and a radio room.",
     "Aircraft can be bought and an aviation squad raised."),
    ("Visitors sign a book at the gate and nobody reads it. The security officer asks for an office, a safe and the right to open the mail.",
     "Less risk of exposure on every contract. From level 2 a recruit who fails his examination does no harm."),
    ("The cookhouse feeds the compound in three sittings. The staff officer reports that the bar across the road does better business than the canteen.",
     "Morale rises faster. Squads at the compound lose fatigue faster."),
    ("The drawing office is a table in the workshop. The engineers ask for a laboratory before they will put their names to a prototype.",
     "Prototypes can be put in hand at class 5. All programmes are finished sooner."),
]
BUILD_TERMS = "\\n\\nLevel [?cm_building^{i}|0] of 5. The next level costs the company $[?cm_bcost^{i}|0]M and takes [?cm_bnext^{i}|0] months."
# Stores (the order of KIT): what the file says of one lot.
KIT_NOTES = [
    "Rifles, machine carbines and pistols for one squad, with a first issue of ammunition. Clients for training courses and for service in the line ask for them.",
    "Mortars, medium machine guns and a rocket launcher, crated with their spares. No client asks for them by name; a squad that has them holds ground it would otherwise give up.",
    "Six three-ton lorries and a fitter's kit, bought at a government sale. Clients for convoy escort ask for them.",
    "Light cars and pick-ups for reliefs and patrols. Clients who want their sites guarded ask for them.",
    "Wheeled armoured cars, second-hand, from a dealer who asks no questions and answers none. Recovery parties ask for them as escort.",
    "Carriers that take a section under armour. Clients with an insurgency on their hands ask for them.",
    "Three tanks and a recovery vehicle from a government that is re-equipping. A client with a front giving way asks for them.",
    "One utility helicopter with its tools and a spare set of blades. Clients with people to bring out ask for it.",
    "One twin-engined freighter on the civil register. Relief commissioners ask for it.",
    "One light aircraft with a camera hatch in the floor. Clients who want ground surveyed ask for it.",
    "Manpack and vehicle sets with a charging engine. Clients who want staff advisers ask for them, and so does anyone whose work is not to be traced.",
]
KIT_TERMS = "\\n\\nIn store: [?cm_gear^{i}|0] fit for issue, [?cm_damage^{i}|0] damaged. One lot costs the company ${price}M."
# The programmes (the order of PROGRAMS): what the file says, and what the finished work changes.
PROGRAM_NOTES = [
    ("Every squad packs its own way and no two loads match. The engineers propose one list, one pack and one way of loading a vehicle.",
     "Better odds on every contract."),
    ("A vehicle that bogs is left where it stopped. The engineers propose a winch for every third vehicle and a drill for using it.",
     "Less equipment is lost on contract."),
    ("Squads report in clear over sets that anyone can buy. The engineers propose a cipher attachment and a rule for its use.",
     "Less risk of exposure on every contract."),
    ("A casualty waits for the medical officer to reach him. The engineers and the medical officer propose a kit that the nearest member of the squad can use.",
     "Fewer wounded on every contract."),
    ("Stores go out by road and arrive when the road allows. The engineers propose nets, slings and pallets for delivery from the air.",
     "Every contract costs the company $1M less."),
    ("A design for an armoured car on a commercial chassis, with plates that bolt on in the field. The laboratory wants it proved on a convoy escort before anyone is shown it.",
     "Kept: better odds on convoy protection."),
    ("A design for a field hospital that goes forward by helicopter in six loads. The medical officer wants it proved on an evacuation.",
     "Kept: fewer wounded on every contract."),
    ("A design for a lorry that carries its own workshop and fuel. The quartermaster wants it proved on a relief contract.",
     "Kept: every contract costs the company less."),
    ("A design for one set of radios from the squad to the headquarters. The intelligence officer wants it proved on a reconnaissance.",
     "Kept: better odds on every contract."),
    ("Clothing, rations and medicines made up for hot and wet country. The medical officer wants the kit proved on a counter-insurgency contract.",
     "Kept: squads come home less tired."),
    ("A design for a light scout car that two fitters can strip in a morning. The laboratory wants it proved on a recovery contract.",
     "Kept: better odds on equipment recovery."),
]
PROGRAM_TERMS = ["\\n\\nThe work costs the company $6M and takes the engineers at the compound some months.",
                 "\\n\\nThe work costs the company $35M and takes the laboratory about a year. The prototype is then proved on "
                 "a contract of the kind named, and the design board decides what becomes of it."]

CATEGORIES.update({
    "CM_compound": ("The Compound",
                    "The company's headquarters: its buildings and the squads quartered there. A building is raised one "
                    "level at a time by the company's own crews and paid for from the company's account."),
    "CM_stores": ("Stores and Workshops",
                  "What the company owns and what its engineers are working on. Stores are bought by the lot. A plan "
                  "for a contract takes one lot fit for issue."),
})
TIPS.update({
    "CM_based_tt": "The headquarters is in our hands and is not on the move.",
    "CM_board_tt": "Opens the board's paper. Nothing is paid until a candidate is engaged.",
    "CM_board_room_tt": "The staff is below its establishment ([?cm_staff|0] of [?cm_staff_cap|0]).",
    "CM_board_left_tt": "The board has a candidate left, or has not sat in the last 30 days.",
    "CM_hire_tt": "§R$[?cm_tuition|0]M§! from the company's account. He joins the staff.",
    "CM_hire_exam_tt": "A candidate marked for examination is ready for work in two months.",
    "CM_promotions_tt": "Opens the board's paper. Nothing is paid until a step is given.",
    "CM_promote_tt": "§R$2M§! from the company's account. One grade higher in the department he serves.",
    "CM_funds_tt": "The company holds ${n}M or more.",
    "CM_ransom_tt": "§R$4M§! from the company's account. He is fit for duty in two months.",
    "CM_discharge_tt": "He leaves the staff. His place on the establishment is free.",
    "CM_postings_tt": "Every free member of staff is posted again under the new order.",
    "CM_reform_year_tt": "The form has not been changed in the last 365 days.",
    "CM_reform_tt": "Opens the legal branch's paper. Nothing is paid until a form is chosen.",
    "CM_reform_cost_tt": "§R$8M§! from the company's account. Loyalty §R-10§!. No further change for 365 days.",
    "CM_director_tt": "Opens the list of candidates. Nothing is paid until one is appointed.",
    "CM_appoint_tt": "§R$3M§! from the company's account. Loyalty §G+4§!. The department he comes from gains, the "
                     "present director's loses.",
    "CM_move_tt": "Opens the survey of sites. Nothing is paid until a site is chosen.",
    "CM_move_cost_tt": "§R$5M§! from the company's account. For 30 days the company can build nothing, buy nothing and "
                       "sign no contract.",
    "CM_build_tt": "§R$[?cm_bcost^{i}|0]M§! from the company's account. Level [?cm_bnext^{i}|0] is ready in "
                   "[?cm_bnext^{i}|0] months.",
    "CM_build_funds_tt": "The company holds $[?cm_bcost^{i}|0]M or more.",
    "CM_crew_tt": "A building crew is free.",
    "CM_build_once_tt": "This building is not already being extended.",
    "CM_squad_plan_tt": "Opens the proposal of Operations. Nothing is paid until a trade is chosen.",
    "CM_squad_tt": "The squad is raised or changes its trade, as the paper proposes.",
    "CM_drill_tt": "§R$2M§! from the company's account. Experience §G+[?cm_drill_gain|0]§!, fatigue §R+20§!.",
    "CM_buy_tt": "§R${price}M§! from the company's account. One more lot fit for issue.",
    "CM_repair_tt": "§R$[?cm_fix_cost|0]M§! from the company's account. The lot is fit for issue again.",
    "CM_repair_funds_tt": "The company holds $[?cm_fix_cost|0]M or more.",
    "CM_rifles_tt": "§R100§! infantry equipment from the army's stocks. One more lot of small arms.",
    "CM_rifles_stock_tt": "The army holds 100 infantry equipment.",
    "CM_fund_tt": "§R${fee}M§! from the company's account. The engineers begin work.",
    "CM_fund_idle_tt": "No other programme is in hand.",
    "CM_fund_staff_tt": "Engineers are at the compound.",
    "CM_design_1_tt": "The company's squads have the benefit of the design from today.",
    "CM_design_2_tt": "The State's research of this kind gains a bonus of 25%, once. The company gives up the design.",
    "CM_design_3_tt": "§G$50M§! to the company's account. The company gives up the design.",
    "CM_board_later_tt": "The design board's three courses stay open under Stores and Workshops.",
    "CM_motor_tt": "The compound has a motor pool.",
    "CM_air_tt": "The compound has an air station.",
    "CM_lab_tt": "The compound has a development laboratory.",
    "CM_class5_tt": "The company is of class 5.",
    "CM_engineers10_tt": "The engineering strength is 10 or more.",
    "CM_not_moving_tt": "The headquarters is not on the move.",
    "CM_staff2_tt": "The staff numbers three or more.",
    "CM_drill_fresh_tt": "A squad at the compound is rested enough to train.",
})


# --- The French and Soviet versions -------------------------------------------------------------
# Each family's papers are in a file of their own (texts_fr.py, texts_sov.py). They carry the same
# facts, values and options as the general versions above.

def adopt(draft):
    """Add a family's versions, its dated offices and its sources to the papers."""
    family = draft.FAMILY
    assert family in FAMILIES, family
    for name, (rows, source) in draft.OFFICES.items():
        assert name.startswith(family + "_"), name
        dated(name, rows)
        if source.startswith("https://invented.invalid"):
            INVENTED.extend(text for _last, text in rows)
    for n, body in draft.TEXTS.items():
        held = DOCS[n]
        for field, new in (("t", draft.TITLES[n]), ("d", body)):
            if isinstance(held[field], str):
                held[field] = {"gen": held[field]}
            for name, text in (new.items() if isinstance(new, dict) else [(family, new)]):
                assert name not in held[field] and name.split("_")[0] == family, (n, name)
                held[field][name] = spelt(name, doc(text)).replace("[DATE]", DATE) if field == "d" else text
        for j, label in draft.OPTIONS[n].items():
            general = held["o"][j]
            if isinstance(general, str):
                if general == label:
                    continue
                general = held["o"][j] = {"gen": general}
            general[family] = label
        # Links in the bibliography are plain ASCII: a Cyrillic address is written in its percent form.
        lines = ["".join(c if c.isascii() else urllib.parse.quote(c) for c in line) for line in draft.SOURCES[n]]
        note = [line for line in held["sources"] if line.startswith("(")]
        held["sources"] = ([line for line in held["sources"] if not line.startswith("(")] +
                           [line for line in lines if not line.startswith("(") and line not in held["sources"]] + note)


import texts_fr  # noqa: E402
import texts_sov  # noqa: E402

adopt(texts_fr)
adopt(texts_sov)
