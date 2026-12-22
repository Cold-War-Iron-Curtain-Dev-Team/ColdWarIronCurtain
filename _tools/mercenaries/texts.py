"""The papers: every event of Private Military Affairs as a document of its country and date.

A text is kept by event, family and period. The families are those of catalogue.FAMILIES plus
"gen" (everyone else); the periods are catalogue.PERIODS. A version is named "us_b" (family and
period), "us" (that family at any date), "gen_b" or "gen". The game shows the most particular
one that exists; "gen" must exist, so no country ever reads an empty page.

The standard, with the sample the lead approved on 2026-12-22 and the sources for each form, is
in _tools/mercenaries/README.md (section "Writing").
"""
from catalogue import *
from common import *
from tables import day, dated

CELLS = [(family, period) for family in (*FAMILIES, "gen") for period in PERIODS]
# Event number -> {"t": title, "d": text, "o": {option number: label}, "sources": [lines]}.
# A title, text or label is one string, or a table of versions.
DOCS = {}


def paper(n, title, text, options=None, sources=()):
    assert n not in DOCS, n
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
    """Names of staff as papers quote them. Run after roster.py has written CM_first and CM_last."""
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
    "Supports: the first Under Secretary of Defense for Policy, 14 August 1978",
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
    "1st Battalion, 12th Cavalry, Combat After Action Report, 12 June 1966 (Vietnam Helicopter Pilots Association). "
    "https://www.vhpa.org/KIA/panel/battle/66060310.HTM Supports: heading, numbered paragraphs, 'FOR THE COMMANDER' "
    "and the headings of an after action report",
    "FM 101-5, Staff Officers' Field Manual, 1968. https://archive.org/details/FM_101_5_S_O_P_1968 Supports: the five "
    "paragraphs of an order and 'Acknowledge'",
    "Disposition Form (DA Form 2496), 1972, CIA reading room. "
    "https://archive.org/details/cia-readingroom-document-cia-rdp78-05927a000100150007-6 Supports: the form's fields "
    "and 'It is requested that'",
    "FRUS 1964-68 vol. XXIII, doc. 547. https://history.state.gov/historicaldocuments/frus1964-68v23/d547 Supports: "
    "the State Department telegram's numbered paragraphs and dropped articles",
    "CIA, rules for memoranda, 1952. https://archive.org/details/CIA-RDP78-04718A000600100006-0 Supports: MEMORANDUM "
    "FOR, SUBJECT, numbered paragraphs, no salutation",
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
    "Ministry of Defence memorandum of 1969, file CJ 3/2 (CAIN, Ulster University). "
    "https://cain.ulster.ac.uk/tna/1969/tna_CJ_3-2_1969-nd.pdf Supports: 'Copy No' and the D/DS6 file reference",
]
NOTE = "(The paper is invented. Its form, its offices and the firms it names are from the sources above; the general form is a plain one of our own.)"

# The United States: the office that answers for military assistance abroad.
US_ISA = dated("us_isa", [
    ("1953.6.29", "The Secretary of Defense"),
    ("1993.7.5", "Assistant Secretary of Defense (International Security Affairs)"),
    ("1994.4.11", "Assistant Secretary of Defense (Regional Security Affairs)"),
    (None, "Assistant Secretary of Defense (International Security Affairs)")])

# Britain: the minister, his office and the diplomats, as a paper of the day would write them.
UK_MINISTER = dated("uk_minister", [("1964.3.31", "the Minister of Defence"), (None, "the Secretary of State")])
UK_MINISTER_CAP = dated("uk_minister_cap", [("1964.3.31", "The Minister of Defence"), (None, "The Secretary of State")])
UK_TO = dated("uk_to", [("1964.3.31", "Minister (through Permanent Secretary)"), (None, "S of S (through PUS)")])
UK_PS = dated("uk_ps", [("1964.3.31", "PS/Minister"), (None, "PS/S of S")])
UK_PUS = dated("uk_pus", [("1964.3.31", "The Permanent Secretary"), (None, "The Permanent Under-Secretary of State")])
UK_FO = dated("uk_fo", [("1968.10.16", "Foreign Office"), (None, "Foreign and Commonwealth Office")])
UK_FO_CAPS = dated("uk_fo_caps", [("1968.10.16", "FOREIGN OFFICE"), (None, "FOREIGN AND COMMONWEALTH OFFICE")])
UK_REF = dated("uk_ref", [("1964.3.31", "MOD 41/7"), ("1985.1.1", "D/DS6/41/7"), (None, "MOD 41/7")])

# A firm that would take a company's unpaid staff, and the firm a founding paper holds up as the
# pattern. Both are real and named only in their years (catalogue.FIRM_TABLE has the sources).
RIVAL = selector("rival", [
    ("cwic_merc_fam_us = yes date < 1961.1.1", "Flying Tiger Line"),
    ("cwic_merc_fam_us = yes date < 1987.1.1", "Dynalectron"),
    ("cwic_merc_fam_us = yes", "DynCorp"),
    ("cwic_merc_fam_uk = yes date < 1975.1.1", "Airwork"),
    ("cwic_merc_fam_uk = yes date < 1989.1.1", "Control Risks"),
    ("cwic_merc_fam_uk = yes", "Saladin Security"),
    ("date < 1960.1.7", "Transocean Air Lines"),
    ("date < 1975.1.1", "Airwork"),
    ("date < 1987.1.1", "Vinnell"),
], "DynCorp")
PRECEDENT = selector("precedent", [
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
BROCHURES = dated("brochures", [
    ("1960.1.6", "Airwork and Transocean have both sent brochures."),
    ("1971.12.31", "Airwork has sent a brochure."),
    ("1974.12.31", "Airwork and COFRAS have both sent brochures."),
    ("1986.12.31", "Vinnell and Airwork have both sent brochures."),
    (None, "MPRI and Vinnell have both sent brochures.")])

# What a real company's own people did on the day its payroll failed. A person is named only in
# the years he ran the firm; any other company, or any later year, gets the plain line.
PAY_SCENE = selector("pay_scene", [
    (check(f"cm_name = {own_name(3)}") + " date < 1960.1.7",
     "Mr. Orvis M. Nelson addressed the flight crews in the Oakland hangar at 0800 and told them that no funds were on hand."),
    (check(f"cm_name = {own_name(1)}") + " date < 1954.1.1",
     "Mr. Whiting Willauer addressed the crews in the hangar at 0800 and told them that no funds were on hand."),
    (check(f"cm_name = {own_name(6)}") + " date < 1973.1.1",
     "Colonel David Stirling telephoned this morning. He has put in money of his own but cannot meet the whole sum."),
    ("cwic_merc_fam_uk = yes", "[CM_director] telephoned this morning. The company's bankers will not extend its overdraft."),
], "[CM_director] addressed the employees at 0800 and told them that no funds were on hand.")
PAY_ABROAD = selector("pay_abroad", [
    (check(f"cm_name = {own_name(3)}") + " date < 1960.1.7",
     "Three aircraft are at Wake Island and one is at Karachi. Fuel at both stations is on credit, and the Karachi agent has asked for cash."),
], "Fuel and stores at the out-stations are on credit. Two suppliers have asked for cash.")
SRC_OWN = [
    "Transocean Air Lines, Wikipedia (W). https://en.wikipedia.org/wiki/Transocean_Air_Lines Supports: Orvis Nelson, "
    "Oakland, and the payrolls the line missed in 1959",
    "Watchguard International, Powerbase. https://powerbase.info/index.php/Watchguard_International Supports: David "
    "Stirling as the company's head until 1972",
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
    choices("log_team", "cm_log_s^cm_log", ["Squad " + s for s in CALLSIGNS], "the contractor's own staff", start=0)
    selector("log_signer", [(check("cm_log_by^cm_log = 0"), "[CM_director]\\nDirector")], "Contract Manager")


account()
paper(1, {"us": "Contract After Action Report", "uk": "Report on Completion", "gen": "Final Report on a Contract"}, {
    "us": doc("""
CONFIDENTIAL
HEADQUARTERS, [CM_log_author]
[GetDateText]
SUBJECT: Contract After Action Report, [CM_logjob], [?cm_log_country^cm_log.GetName]
TO: [CM_us_isa]

1. Reporting Officer: [CM_log_officer].
2. Task Organization: [CM_log_team].
3. Execution: [CM_log_exec]
4. Results: Mission [CM_log_done]. Casualties: [CM_log_cas]. Equipment: [CM_log_kit].[CM_log_bn]
5. Settlement: $[?cm_log_paid^cm_log|0]M received. Outlay $[?cm_log_cost^cm_log|0]M.
6. Commander's Analysis: [CM_log_view]
7. Recommendation: [CM_log_rec]

FOR THE COMMANDER:
[CM_log_signer]"""),
    "uk": doc("""
CONFIDENTIAL
[CM_log_author]
[GetDateText]
To: [CM_uk_pus], Ministry of Defence
[CM_logjob]: [?cm_log_country^cm_log.GetName]. REPORT ON COMPLETION

Sir,
I have the honour to submit the report on the above contract, which closed today.
1. The work was in the charge of [CM_log_officer], with [CM_log_team].
2. [CM_log_exec]
3. Result: [CM_log_done]. Our casualties: [CM_log_cas]. Stores: [CM_log_kit].[CM_log_bn]
4. US$[?cm_log_paid^cm_log|0]M has been received. The outlay was US$[?cm_log_cost^cm_log|0]M.
5. [CM_log_view]
6. Recommendation. [CM_log_rec]
I have the honour to be, Sir,
Your obedient servant,
[CM_log_signer]"""),
    "gen": doc("""
CONFIDENTIAL
[CM_log_author]
[GetDateText]
To: the Minister of Defence
Subject: [CM_logjob] for [?cm_log_country^cm_log.GetNameDef]. Final report

1. The contract closed today. In charge: [CM_log_officer], with [CM_log_team].
2. Course of the work. [CM_log_exec]
3. Result: [CM_log_done]. Casualties: [CM_log_cas]. Equipment: [CM_log_kit].[CM_log_bn]
4. Accounts. Received: $[?cm_log_paid^cm_log|0]M. Spent: $[?cm_log_cost^cm_log|0]M.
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
HEADQUARTERS
[CM_company]
[?cm_base.GetName]
[GetDateText]
SUBJECT: Deficiency of Company Funds
TO: The Secretary of the Air Force

1. Payroll for the month just closed, in the amount of $[?cm_payroll|1]M, was not met.
2. [CM_pay_scene]
3. [CM_doc_person] replied for the employees. They will complete the work now in hand. They will not accept new work until the month is paid.
4. [CM_pay_abroad]
5. The mechanics have given notice that work on the overhaul line will stop on Friday.
6. An advance of $10M is requested against sums due the company for government work.
7. The Air Force auditor on station recommends against it. He states that the company's books for the month are not closed.

For the President:
FRANK DWYER
Treasurer"""),
    "us_b": doc("""
CONFIDENTIAL
DISPOSITION FORM
REFERENCE: [CM_company], Comptroller
SUBJECT: Non-payment of Monthly Payroll
TO: Director   FROM: Comptroller   DATE: [GetDateText]

1. The company owes its employees $[?cm_payroll|1]M for the month just closed. The operating account cannot cover it.
2. The bank declined the transfer at 0940 this date. The paymaster, Ralph Tolliver, informed the detachment commanders at 1100.
3. At 1400 [CM_doc_person] delivered a petition bearing 41 signatures. It asks for payment in full by Friday and for the allotments to families in the United States to be paid first.
4. Seven employees have asked for their contracts and passports. Two have been interviewed by [CM_rival]. Four hold ratings we cannot replace in under ninety days.
5. It is requested that the Department of Defense advance $10M against future contract receipts.
6. The General Counsel does not concur. He holds that one advance will be read as a guarantee of every payroll that follows.
7. A decision is needed by 1200 Thursday.

CARL NOVAK
Comptroller"""),
    "us_c": doc("""
FOR OFFICIAL USE ONLY
[CM_company]   [GetDateText]
MEMORANDUM FOR Under Secretary of Defense for Policy
SUBJECT: Request for Bridge Funding, Monthly Payroll

1. References:
a. Payroll register for the month just closed.
b. Bank notice of yesterday's date.
2. [CM_company] could not fund its payroll of $[?cm_payroll|1]M. Direct deposits to 212 employees were returned this morning.
3. The field staff learned of it from home. Spouses called the team house before headquarters did.
4. [CM_doc_person] reports for the field staff that work will continue through Friday. Nine employees have open offers from [CM_rival] at higher pay.
5. No client has been told. The first call from one is expected Monday.
6. Request $10M in bridge funding. The Office of General Counsel nonconcurs, citing the lack of an existing obligation.
7. POC is the undersigned.

EUGENE CONLEY
Chief Financial Officer"""),
    "uk": doc("""
CONFIDENTIAL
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

[GetDateText]
A. J. PRICE
Assistant Secretary"""),
    "gen": doc("""
CONFIDENTIAL
MINISTRY OF DEFENCE
Finance Department
[GetDateText]
To: the Minister
Subject: [CM_company]. Wages not paid

1. [CM_company] did not pay its wages for the month just ended. The sum owed is $[?cm_payroll|1]M. Its account at the bank is empty.
2. [CM_director] came to the Ministry this morning. He asks for $10M within the week, to be repaid from future contracts.
3. A letter from the staff at [?cm_base.GetName] was handed in at noon. It carries 38 signatures. The first is that of [CM_doc_person]. They will finish the work in hand and take no new work until they are paid.
4. Seven of the signatories have asked for their papers. Our attache reports that [CM_rival] has approached two of them.
5. The Ministry of Finance is against an advance. It expects a second request within the quarter.
6. This Department is for it. To raise such a staff again would cost more than $10M and take a year.
7. Your decision is requested by Thursday.

Head of the Finance Department"""),
}, {1: {"us": "Approve the advance of $10M.", "uk": "Approve the advance.", "gen": "Grant the advance of $10M."},
    2: {"us": "Disapprove. The company will meet its own payroll.", "uk": "Refuse it.",
        "gen": "Refuse. The company must find the money."}},
    SRC_FORMS_US + SRC_FORMS_US_A + SRC_FORMS_US_C + SRC_FORMS_UK + SRC_OFFICES_US + SRC_OFFICES_UK + SRC_OWN + [NOTE])


# --- 10 and 26: the press has the story --------------------------------------------------------
# 10 when the work was abroad (the embassy there reports), 26 when it was at home.

paper(10, {"us_b": "Press Inquiry", "uk_b": "Press Inquiry", "gen": "Press Inquiry"}, {
    "us_b": doc("""
SECRET
TELEGRAM. IMMEDIATE
FROM: AmEmbassy, [?cm_leak_client.GetName]
TO: SecState
Subject: Press Inquiry, [CM_company] Personnel

1. Washington Post correspondent called on press attache 1630 local. Has passenger list for charter which landed last week, and photograph of two crates with stenciling legible.
2. List carries 31 names. Correspondent has matched six to US Army retired rolls. Has also traced charter payment to an account used by DOD contracting office.
3. He asked three questions: who employs these people, who paid for aircraft, whether Congress was informed. Said story runs tomorrow with or without reply.
4. Foreign Minister called me in at 1800. Host government will say it hired a private American company and knows nothing of any USG role. He asked that we say nothing to contradict this.
5. Defense Attache believes denial will not survive the photograph. Recommends we acknowledge contract and call it commercial.
6. Station disagrees. An acknowledgement confirms the account, and same account pays for other work in area.
7. Request guidance by 0600 Zulu."""),
    "uk_b": doc("""
SECRET
FROM [?cm_leak_client.GetName] TO [CM_uk_fo_caps]
Cypher/OTP
No. 412 of [GetDateText]
IMMEDIATE

The Sunday Times correspondent came to see me this afternoon. He holds a list of nine British subjects now serving here with [CM_company], with their former regiments, and knows by whom their air fares were paid.
2. I told him that I could not discuss it. He said that his paper had enough to print on Sunday and that he had come only as a courtesy.
3. Two of the nine left the Army this year. If their names appear, questions in the House are certain.
4. The Defence Attache would have us say plainly that a private company employs them. In his view the public will accept this, and the paper has the receipts.
5. I disagree. Any statement that we know their employer invites the question of when we knew.
6. The correspondent will telephone at noon tomorrow. I should be grateful for instructions before then."""),
    "gen": doc("""
SECRET
TELEGRAM. URGENT
From: the Embassy in [?cm_leak_client.GetName]
To: the Minister of Foreign Affairs
[GetDateText]

1. A Reuters correspondent called at the Embassy today. He has a list of the staff of [CM_company] working in this country and a copy of one payment order from our Ministry of Defence.
2. He asked who employs them and who pays. I answered that I had no instructions. He will send his report tomorrow evening.
3. The Foreign Ministry here asked me this afternoon to say nothing. Its own statement will name a private company and no government.
4. The military attache advises that we admit the contract and call it commercial. He thinks the payment order cannot be explained away.
5. I advise silence. An admission will bring questions about the other contracts.
6. I request instructions by noon tomorrow.

The Ambassador"""),
}, {1: {"us": "Acknowledge the contract.", "uk": "Say that a private company employs them.", "gen": "Admit the contract."},
    2: {"us": "No comment.", "uk": "Decline to comment.", "gen": "Say nothing."}},
    SRC_FORMS_US + SRC_FORMS_UK + SRC_OFFICES_UK + [NOTE])

paper(26, "Press Inquiry", doc("""
CONFIDENTIAL
MINISTRY OF DEFENCE
Press Office
[GetDateText]
To: the Minister
Subject: Newspaper inquiry about [CM_company]

1. A reporter telephoned this office at 1100. He has the company's contract with this Ministry and the names of eleven of its staff.
2. He asked whether the Ministry pays the company, from which vote, and whether the Assembly was told. He prints on Sunday.
3. The Press Office proposes to confirm the contract in two sentences and give no figures. It expects the story to be dropped within the week.
4. The Security Department objects. The names came from inside, and a statement tells the source that his papers were genuine.
5. Your decision is needed before 1800 tomorrow.

Head of the Press Office"""),
      {1: "Confirm the contract.", 2: "Say nothing."}, [NOTE])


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
    odds = {"us": "Estimated likelihood of satisfactory completion [?cm_win{k}|0] in 100.",
            "uk": "We rate its chance of success at [?cm_win{k}|0] in 100.",
            "gen": "Chance of success: [?cm_win{k}|0] in 100."}
    short = "[?cm_win{k}|0] in 100."
    for k, letter in ((1, "a"), (2, "b"), (3, "c")):
        if k == 1:
            rows = []
            for i, row in seq(FIRM_TABLE):
                lines = [(None, row["line"])] if isinstance(row["line"], str) else row["line"]
                for last, text in lines:
                    rows.append((check(f"cm_short1 = {i}") + (f" date < {day(last, 1)}" if last else ""), text))
            selector("firm_line_1", rows, "A company formed by former staff of a state company.")
        else:
            copied(f"firm_line_{k}", "firm_line_1", [("cm_short1", f"cm_short{k}")])
        shown = check(f"cm_short{k} > 0") + (" NOT = { cwic_merc_d_own_ready = yes }" if k == 3 else "")
        selector(f"src{k}", [(call("fam_" + family) + " " + shown,
                              f"\\n{letter}. [CM_short{k}]. [CM_firm_line_{k}] " + (odds[family] if k == 1 else short).format(k=k))
                             for family in ("us", "uk")] +
                 [(shown, f"\\n{letter}. [CM_short{k}]. [CM_firm_line_{k}] " + (odds["gen"] if k == 1 else short).format(k=k))], "")
    own = "cwic_merc_has_company = yes cwic_merc_d_own_ready = yes"
    line = "[CM_company], our own. Its staff would be asked for a plan."
    selector("src_own", [(own + " " + check("cm_short2 > 0"), "\\nc. " + line),
                         (own + " " + check("cm_short1 > 0"), "\\nb. " + line), (own, "\\na. " + line)], "")
    selector("src_none", [(own, ""), (check("cm_short1 > 0"), "")],
             " none. No firm on the list takes this kind of work today. The order can go to open tender.")


sources_on_offer()
ENGAGE = {k: {"us": f"Award to [CM_short{k}].", "uk": f"Engage [CM_short{k}].", "gen": f"Engage [CM_short{k}]."}
          for k in (1, 2, 3)}
paper(20, {"us_b": "Selection of Contractor", "uk_b": "Choice of Contractor", "gen": "Choice of Contractor"}, {
    "us_b": doc("""
CONFIDENTIAL
DISPOSITION FORM
SUBJECT: Selection of Contractor, [CM_job]
TO: Secretary of Defense   FROM: ASD (ISA)   DATE: [GetDateText]

1. Action Requested: Selection of a source for the work described below.
2. Schedule: [CM_job] ([CM_privacy]). Term [?cm_term|0] days. Price $[?cm_quote|0]M, one quarter payable on signature. Risk to contractor personnel [?cm_threat|0] in 100.[CM_order_grade]
3. Sources considered:[CM_src1][CM_src2][CM_src3][CM_src_own][CM_src_none]
4. The Comptroller objects to an award without competition and asks for an open tender of thirty days. [CM_urgency]
5. Funds are available. The full price will be set aside when a source is selected.

ROBERT FERRIS
Colonel, USA
for the Assistant Secretary"""),
    "uk_b": doc("""
CONFIDENTIAL
LOOSE MINUTE
[CM_uk_ref]
[CM_uk_ps]
[CM_job]: CHOICE OF CONTRACTOR

1. [CM_uk_minister_cap] is asked to choose a contractor for this work: [CM_job] ([CM_privacy]), [?cm_term|0] days, US$[?cm_quote|0]M, a quarter on signature. We put the risk to the contractor's staff at [?cm_threat|0] in 100.[CM_order_grade]
2. The firms which could begin at once are:[CM_src1][CM_src2][CM_src3][CM_src_own][CM_src_none]
3. Contracts Branch wishes to go to open tender for thirty days. [CM_urgency]
4. Finance Branch confirms that the full sum can be set aside.

[GetDateText]
C. R. HUGHES"""),
    "gen": doc("""
CONFIDENTIAL
MINISTRY OF DEFENCE
Contracts Department
[GetDateText]
To: the Minister
Subject: [CM_job]. Choice of contractor

1. The Minister's decision is requested on who is to have this order.
2. Terms: [CM_job] ([CM_privacy]). [?cm_term|0] days. Fee $[?cm_quote|0]M, one quarter on signature. Risk to the contractor's staff: [?cm_threat|0] in 100.[CM_order_grade]
3. Firms able to begin at once:[CM_src1][CM_src2][CM_src3][CM_src_own][CM_src_none]
4. The Finance Department asks for an open tender of thirty days. [CM_urgency]
5. The whole fee is set aside on the day of the decision.

Head of the Contracts Department"""),
}, {1: {"us": "Advertise for thirty days.", "uk": "Go to open tender.", "gen": "Put the order to open tender."},
    2: ENGAGE[1], 3: ENGAGE[2], 4: ENGAGE[3],
    5: {"us": "Assign [CM_company].", "uk": "Give it to [CM_company].", "gen": "Give the order to [CM_company]."},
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
    "US Senate, 'Church Committee'. https://www.senate.gov/about/powers-procedures/investigations/church-committee.htm "
    "Supports: the committee's dates, 27 January 1975 to 29 April 1976",
    "CIA, 'CIA Acquires CAT'. https://www.cia.gov/stories/story/cia-acquires-cat Supports: Civil Air Transport as an "
    "agency proprietary from 23 August 1950",
]
paper(22, {"us_b": "Establishment of a Military Services Company", "uk_b": "Proposed Military Company",
           "gen": "A Company for Military Services Abroad"}, {
    "us_b": doc("""
SECRET
MEMORANDUM FOR: The Secretary of Defense
SUBJECT: Establishment of a Military Services Company
[GetDateText]

1. Action Requested: It is requested that you select a form of organization for the company discussed last week.
2. All five forms require $20M in working capital and $5M in expenses. The company will be located in [Root.Capital.GetCapitalVictoryPointName].
3. Forms available:
a. Government corporation. Directors named by this Department. Its work will be attributed to the United States.
b. Private corporation[CM_like_private]. Cheapest to run. Employees will leave if pay is late.
c. Volunteer corps. Limited to friendly and allied governments.
d. Veterans' association. Experienced personnel, low training costs.
e. Proprietary[CM_like_front]. Hardest to trace.
4. The Army favors (b). The Central Intelligence Agency favors (e) and points to its experience with Civil Air Transport and its successors.
5. The General Counsel opposes (e). [CM_gc_reason]
6. [CM_director] has agreed to serve as director under any form but (c).

DONALD PRUITT
Special Assistant"""),
    "uk_b": doc("""
SECRET
Copy No. 3 of 12
MINISTRY OF DEFENCE
PROPOSED MILITARY COMPANY: MEMORANDUM BY THE LEGAL ADVISER

1. Ministers have agreed in principle that a company should be formed to supply military services overseas. This paper sets out the forms it might take.
2. In each case the capital would be US$20M and the costs of formation US$5M. The office would be in [Root.Capital.GetCapitalVictoryPointName].
3. The forms are:
a. a public corporation, with a board appointed by [CM_uk_minister];
b. a private limited company, on the lines of Airwork;
c. a volunteer corps, serving friendly governments only;
d. an ex-Service association, which could recruit through the regiments;
e. a trading company in Jersey, with no visible connection with this Department.
4. The Treasury prefers (b). The [CM_uk_fo], speaking also for another service, prefers (e).
5. I must advise against (e). If a director were questioned in court, the connection would come out in a day.
6. [CM_director], who retires this year, is willing to serve as director.

[GetDateText]"""),
    "gen": doc("""
SECRET
MINISTRY OF DEFENCE
Legal Department
[GetDateText]
To: the Minister
Subject: A company for military services abroad. Its legal form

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
CONFIDENTIAL
Copy No. 2 of 4 copies
[CM_company], Operations
[GetDateText]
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
CONFIDENTIAL
Copy No. 2 of 4
[CM_company]
[GetDateText]
[CM_brief]: [?cm_employer.GetName]. OUTLINE PLAN
Refs: A. Tender of the Government of [?cm_employer.GetNameDef].

1. Requirement. [CM_plan_mission] The term is [?cm_period|0] days, the fee US$[?cm_fee|0]M and the risk [?cm_risk|0] in 100.
2. Command. [CM_person]. Stores: [CM_load].
3. Plans.
a. Plan A. Squad [CM_pk1_call] ([CM_pk1_role]) as it stands. Success [?cm_pk1_odds|0], wounded [?cm_pk1_injury|0], exposure [?cm_pk1_leak|0]. Outlay US$[?cm_pk1_cost|0]M.
b. Plan B. As Plan A, with more vehicles, a doctor and a reserve. Success [?cm_pk2_odds|0], wounded [?cm_pk2_injury|0], exposure [?cm_pk2_leak|0]. Outlay US$[?cm_pk2_cost|0]M.[CM_pk3_line]
4. Remarks. [CM_plan_note] [CM_person] asks for Plan B. The Secretary to the Company prefers Plan A as the cheaper.[CM_pk_note]

E. W. GRANT
Captain
for Operations Officer"""),
    "gen": doc("""
CONFIDENTIAL
[CM_company]
Operations Section
[GetDateText]
To: the Director
Subject: Tender of [?cm_employer.GetNameDef]. [CM_brief]. Plan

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
                   "A paper from the legal branch proposes a company owned by this government, with six staff, two "
                   "squads and an office in [Root.Capital.GetCapitalVictoryPointName]. It cites " + PRECEDENT + " throughout as the precedent."),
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
