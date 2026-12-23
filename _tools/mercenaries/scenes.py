"""The scenes: events told as long-form fiction, in the lead's own voice (ruling of 2026-12-22).

A scene runs over pages. A page is an event of its own; the button at its foot opens the next, and the
options stand on the last. The first page has the scene's number, the ones after it that number plus
100, plus 200. The rules of the voice and of the sources are in README.md, section "Writing".

A paragraph is one line of text here. Speech stands in plain double quotes: the build lets them through
for the keys in SPOKEN and for no others.
"""
from common import *
from tables import day

SCENES = {}
SPOKEN = set()
# At 1080 the page holds 32 lines of about 80 characters with two options, 34 with one.
PAGE_LINES = {1: 34, 2: 32, 3: 30, 4: 28, 5: 26}


def scene(n, title, pages, turns, options, sources, who, first, last, test=""):
    """who, first, last, test: the country that reads it, its first and last day, and what must hold.
    turns: the button at the foot of each page but the last. options: (label, effects, ai weight)."""
    assert n not in SCENES and len(turns) == len(pages) - 1 and 39 < n < 100, n
    SCENES[n] = dict(title=title, pages=[[p.strip() for p in page.strip().split("\n\n")] for page in pages], turns=turns,
                     options=options, sources=sources, who=who, first=first, last=last, test=test)


def page_id(n, k):
    return n + 100 * k


def build():
    events, incidents = ["add_namespace = cwic_merc"], []
    for n, held in sorted(SCENES.items()):
        title = loc(f"cwic_merc.{n}.t", held["title"])
        for k, page in enumerate(held["pages"]):
            key = f"cwic_merc.{page_id(n, k)}"
            SPOKEN.add(loc(key + ".d", "\\n\\n".join(page)))
            if k < len(held["turns"]):
                # The next page opens at once, also while the game is paused.
                label = loc(key + ".a", held["turns"][k])
                rows = [block("option", "name = " + label, "country_event = { id = cwic_merc." + str(page_id(n, k + 1)) + " }")]
                SPOKEN.add(label)
            else:
                rows = []
                for j, (text, effects, weight) in enumerate(held["options"]):
                    label = loc(key + "." + "abcde"[j], text)
                    SPOKEN.add(label)
                    rows.append(block("option", "name = " + label, effects, f"ai_chance = {{ factor = {weight} }}"))
            note = join("# Sources:", *("#   " + line for line in held["sources"])) if k == 0 else f"# Page {k + 1} of cwic_merc.{n}."
            events.append(join(note, block("country_event", "id = " + key, "title = " + title, f"desc = {key}.d",
                                           "is_triggered_only = yes", *rows)))
        incidents.append(cond(
            f"tag = {held['who']} date > {day(held['first'], -1)} date < {day(held['last'], 1)} "
            f"NOT = {{ has_country_flag = cm_scene_{n} }} {held['test']}".strip(),
            f"set_country_flag = cm_scene_{n}", f"country_event = {{ id = cwic_merc.{n} }}"))
    write("events/CWIC_Mercenaries_scenes.txt", join(*events))
    write("common/scripted_effects/CWIC_Mercenaries_scenes.txt", join(
        "# Which scene a country reads this month. Called once a month for a country in its scope.",
        effect("scenes", *incidents)))


# --- Katanga, 1960 to 1963 ------------------------------------------------------------------------

SECEDED = "has_global_flag = katanga_seceded NOT = { has_global_flag = katanga_reintegrated }"

scene(40, "The Green Ledger", ["""
The President received them in the small study at the back of the pink palace, because the large one had a view of the United Nations. It was the dry season, the cold part of it. Somebody had lit a fire, and the fire had opinions about the chimney. Through the window one could see the garden wall, two gendarmes playing cards on the bonnet of a jeep, and beyond the roofs the big stack of the Union Miniere, smoking away over Elisabethville exactly as it had under the Belgians, which everyone in the room found steadying and nobody mentioned.

The letter lay on the desk between the telephone and a tin of English biscuits. Two pages, on very good paper.

"Well, read it," said Tshombe.

Joseph Yav, Secretary of State for National Defence, read it in the voice he kept for obituaries. Paragraph A-2 of the Security Council's resolution of 21 February: all foreign military personnel not under United Nations command, and all mercenaries, to leave the Congo. The representative would therefore be obliged for a list. Every foreign officer, NCO and volunteer with the Gendarmerie; his unit, his station, his rate of pay.

"By when?"

"Friday."

"He is always obliged by Friday." The President took a biscuit. "Have we such a list?"

There was a silence of the kind that has a ledger in it. Mr. Kibwe of Finance, who had carried the thing across town inside his raincoat, laid it on the desk. It was green, with a ribbon.

"It is very complete," he said unhappily.
""", """
It was. Five hundred and ten foreign officers and NCOs, against a hundred and forty-two of their own. Belgians who had stayed on when the Force Publique did not. French officers who had lost Indochina and disliked the way Algeria was going. Rhodesians and South Africans signed on in Bulawayo and Johannesburg, six months at a hundred to a hundred and eighty pounds a month. Against each name stood his danger money, and the bank in Brussels where two-thirds of his pay went before he ever saw it.

"Give it to them," said Kimba. The Foreign Minister had been a reporter on the Essor du Congo and had never quite got the ink off. "I worked on a newspaper. What you print is dead by Sunday. What you deny, you are still denying at Christmas. Refuse, and it is read out in New York as proof that we defy the Council. Then their people at Luano stop counting our arrivals and start arresting them."

"They will arrest them anyway. You would only spare them the looking." Yav had not raised his voice; he seldom did. "Every man in that book can be driven to the airport and put on an aircraft for Brussels. Take them out and I have a hundred and forty-two cadres, and some thousands of soldiers who hold a map as one holds a menu. There is no book. There are a few advisers. There are always a few advisers."

"There is also the question of who else reads it," said Kibwe. He turned the ledger round with one finger. The last two columns were headed Due and Paid, and they had not agreed since the rains. "The volunteers believe it is the bank."

Munongo of the Interior, who had got Kimba his ministry and had not sat down, looked at him the way a man looks at a dog he is thinking of selling.

Outside, one of the gendarmes had won. Tshombe brushed the crumbs off the Security Council, squared its two pages and felt for his pen.
"""],
      ["Open it."],
      [('"Send it, Evariste. Let them count."',
        "set_country_flag = cm_ledger_sent add_political_power = 25 add_war_support = -0.03", 30),
       ('"What book?"',
        "set_country_flag = cm_ledger_denied add_political_power = -15 add_war_support = 0.03", 70)],
      ["Yearbook of the United Nations 1961, the situation in the Congo. https://static.un.org/depts/dhl/dag/docs/congo61.pdf Supports: 510 foreign officers and NCOs against 142 Congolese cadres in June 1961; the joint commission to list the foreign personnel, June to August 1961",
       "UN Security Council, S/4940, 14 September 1961. https://digitallibrary.un.org/record/631731/files/S_4940-EN.pdf Supports: paragraph A-2 of the resolution of 21 February 1961",
       "UN Security Council, S/4790. https://digitallibrary.un.org/record/631148/files/S_4790-EN.pdf Supports: recruiting in Bulawayo and Johannesburg; six-month terms; 100 to 180 pounds a month",
       "Time, 'World: Who Are the Mercenaries?'. https://time.com/archive/6623294/world-who-are-the-mercenaries Supports: two-thirds of the pay to a Brussels bank; pay cut; 'unpaid irregulars'",
       "Time, 'The Congo: Tshombe's Twilight'. https://time.com/archive/6873311/the-congo-tshombes-twilight/ Supports: Tshombe's pink palace",
       "Chambre des representants de Belgique, Enquete parlementaire (Lumumba), DOC 50 0312/007, 2001. https://www.dekamer.be/FLWB/PDF/50/0312/50K0312007.pdf Supports: the ministers Munongo, Kibwe and Kimba; Joseph Yav, Secretary of State for National Defence from October 1960",
       "Evariste Kimba, Wikipedia (W). https://en.wikipedia.org/wiki/%C3%89variste_Kimba Supports: reporter on the Essor du Congo from 1954; foreign minister of Katanga",
       "Dominique Diur, Wikipedia (W). https://en.wikipedia.org/wiki/Dominique_Diur Supports: Munongo's part in Kimba's appointment",
       "Useni and others, Lubumbashi study, 2024. https://orbi.uliege.be/bitstream/2268/330897/1/useni_cities_2024.pdf Supports: the chimney as a landmark of the town",
       "Lubumbashi, Wikipedia (W). https://en.wikipedia.org/wiki/Lubumbashi Supports: dry winters south of the line, so a cold dry season from June to August",
       "(The scene is invented: the meeting, the letter with its Friday, every spoken word, the ledger and its colour, the fire and the biscuits, and the arrears in it, which rest only on Time's 'unpaid irregulars'.)"],
      "KAG", "1961.6.1", "1961.8.20", SECEDED)
