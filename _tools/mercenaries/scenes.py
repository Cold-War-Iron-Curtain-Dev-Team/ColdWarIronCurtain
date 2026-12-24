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


def scene(n, title, pages, turns, options, sources, who=None, first=None, last=None, test=""):
    """who, first, last, test: the country that reads it, its first and last day, and what must hold.
    It arrives on its first day, or at the next month's check up to its last. A scene with no country
    is called: by a stage of a campaign (catalogue.CAMPAIGNS) or by the answer to another scene.
    turns: the button at the foot of each page but the last. options: (label, effects, ai weight)."""
    assert n not in SCENES and len(turns) == len(pages) - 1 and 39 < n < 100, n
    SCENES[n] = dict(title=title, pages=[[p.strip() for p in page.strip().split("\n\n")] for page in pages], turns=turns,
                     options=options, sources=sources, who=who, first=first, last=last, test=test)


def page_id(n, k):
    return n + 100 * k


TIPS = []


def tip(text):
    """A line of an answer's tooltip: what it sets off, where the game's own line would not say."""
    TIPS.append(text)
    return "custom_effect_tooltip = " + loc(f"CM_scene_tip_{len(TIPS)}", text)


def quiet(*lines):
    """What an answer does without a line of its own in the tooltip."""
    return block("hidden_effect", *lines)


def then(n, days=0):
    """The answer opens another scene, at once or some days on."""
    return f"country_event = {{ id = cwic_merc.{n}" + (f" days = {days}" if days else "") + " }"


def take(case, k):
    """The answer engages the formation of a campaign's stage (catalogue.CAMPAIGNS, counted from 0)."""
    return quiet(put("cm_take", case * 100 + k), call("case_hire"))


LATER = []


def later(who, test, flag, *effects):
    """What an answer sets off afterwards, once, at a month's check: who, what must hold, the flag that
    marks it done, and the effects."""
    LATER.append((who, test, flag, effects))


def before(date, days):
    """The game date some days before the one given."""
    for _ in range(days):
        date = day(date, -1)
    return date


# An answer that engages a formation shows only while the treasury can meet the first quarter.
CAN_HIRE = "trigger = { " + check("cm_phase = 0") + " cwic_merc_can_afford_contract = yes }"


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
                for j, (text, effects, weight, *more) in enumerate(held["options"]):
                    label = loc(key + "." + "abcde"[j], text)
                    SPOKEN.add(label)
                    rows.append(block("option", "name = " + label, *more, effects, f"ai_chance = {{ factor = {weight} }}"))
            note = join("# Sources:", *("#   " + line for line in held["sources"])) if k == 0 else f"# Page {k + 1} of cwic_merc.{n}."
            events.append(join(note, block("country_event", "id = " + key, "title = " + title, f"desc = {key}.d",
                                           "is_triggered_only = yes", *rows)))
        if not held["who"]:
            continue
        year, month, dom = map(int, held["first"].split("."))
        send = then(n)
        if dom > 1:
            # The month's check falls on its first day: the scene is sent ahead to its own day.
            send = join(cond(f"date < {held['first']}", then(n, dom - 1)), block("else", send))
        incidents.append(cond(
            f"tag = {held['who']} date > {day(f'{year}.{month}.1', -1)} date < {day(held['last'], 1)} "
            f"NOT = {{ has_country_flag = cm_scene_{n} }} {held['test']}".strip(),
            f"set_country_flag = cm_scene_{n}", send))
    for who, test, flag, effects in LATER:
        incidents.append(cond(f"tag = {who} NOT = {{ has_country_flag = {flag} }} {test}",
                              f"set_country_flag = {flag}", *effects))
    write("events/CWIC_Mercenaries_scenes.txt", join(*events))
    write("common/scripted_effects/CWIC_Mercenaries_scenes.txt", join(
        "# Which scene a country reads this month, and what an earlier answer now sets off.",
        "# Called once a month for a country in its scope.",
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

# The same sources are named by several scenes.
UN_4940 = "UN Security Council, S/4940, 14 September 1961. https://digitallibrary.un.org/record/631731/files/S_4940-EN.pdf"
UN_4790 = "UN Security Council, S/4790. https://digitallibrary.un.org/record/631148/files/S_4790-EN.pdf"
YB_1961 = "Yearbook of the United Nations 1961, the situation in the Congo. https://static.un.org/depts/dhl/dag/docs/congo61.pdf"
IRG = "Independent Review Group, Jadotville, report to the Minister for Defence (Ireland), 2021. https://www.military.ie/media/lj4na1l4/independent-review-group-report.pdf"
PICARD = "M. Picard, 'Au Katanga, les manigances oubliees de la Francafrique', Afrique XXI, 2024. https://afriquexxi.info/Au-Katanga-les-manigances-oubliees-de-la-Francafrique"
KONGO = "Kongopaedia, on the recruiting of 1960 and 1961 (after R. Pasteger). https://larepublica.cd/kongopaedia/12111/"
DENARD = "B. Denard, memoir of Katanga (a partisan account). https://www.orbspatrianostra.com/ops/ops-katanga/"
TIME_HEART = "Time, 'Congo: The Heart of Darkness', 1961. https://time.com/archive/6623293/congo-the-heart-of-darkness/"
HAMMARSKJOLD = "Report of the Hammarskjold Commission, 2013. http://www.hammarskjoldcommission.org/wp-content/uploads/2012/03/REPORT.pdf"
W_GENDARMERIE = "Katangese Gendarmerie, Wikipedia (W). https://en.wikipedia.org/wiki/Katangese_Gendarmerie"

scene(41, "A Stop at Teheran", ["""
It was the middle of the rains. The Belgian officers who came up the steps of the residence that month shook out their capes on the President's verandah like men who had been promised a different posting.

The cable lay on the desk. Fifty-eight men engaged in Brussels for the Gendarmerie had left by air on the nineteenth of January. They came down at Teheran for fuel, and at Teheran they were recognised for what they were. The complaint reached Brussels before the aircraft reached Katanga.

"So it is known," said Tshombe. He seemed unoffended. His father had been the first Congolese to make a million francs, out of sixteen village stores, and the son kept a shopkeeper's view of secrets: once everybody has one, it cannot be used against you.

Major Guy Weber, who had landed with his company in July and stayed on as the President's military adviser, had brought the other arithmetic. In November the United Nations had counted the Belgians of the Gendarmerie: a hundred and fourteen officers and a hundred and seventeen other ranks, with fifty-eight more officers in the police.

"They count what they mean to remove," he said. "Mr. Hammarskjold asked you for us on the eighth of October, and Brussels told him no. Brussels will not go on saying it. I speak as part of the property."

"And the north?"

"The north wants twice the men we have, and it will not wait for Brussels to make up its mind."
""", """
The price had come with Carlo Huyghe of the Defence secretariat, who had been in the Belgian resistance and then a tail gunner in Lancasters, and so had views on what a man is worth by the month. Offices in Johannesburg and Bulawayo. Six months, renewable. A hundred to a hundred and eighty pounds a month, with danger money. A million francs to the widow; three-quarters of that for an arm.

"It seems a great deal for an arm," said Kibwe. The Union Miniere's royalties were four-fifths of his budget, and he knew to the franc what the State could afford.

"They are attached to them, Minister."

Brussels would go on sending Belgians as well, through an office at 30 rue Marie de Bourgogne which the Union Miniere had furnished, and through a Mr. Marissal, whose instructions from the Minister of African Affairs were that Belgium would continue to help Katanga but could not do so officially.

"Then let Belgium do it unofficially," said Kimba, "and let us not do it at all. A captain who is lent has a king behind him. When he is arrested, an ambassador writes a note. Who writes the note for a man we engaged in an office in Johannesburg? Take them, and we stop being a state with Belgian advisers. We become a mining company with an army, which is what Leopoldville calls us already."

"The Baluba do not read the newspapers," said Weber. "And those men at Teheran will not be the last to be recognised. One gets used to being recognised."

Tshombe looked out at the rain, which had begun on time, and then at the cable, which so far had cost him nothing.
"""],
      ["And the price?"],
      [('"Open the offices. All of them."',
        join(tip("Volunteers are engaged as advisers to the Gendarmerie: [?cm_term|0] days for $[?cm_quote|0]M from the treasury."),
             take(2, 0)), 80, CAN_HIRE),
       ('"No more aeroplanes. The Belgians will do."',
        join(tip("Nobody more is engaged. The Gendarmerie keeps the officers Brussels lends it, for as long as Brussels lends them."),
             quiet(cond(check("cm_phase = 0"), put("cm_case", 0)))), 20)],
      [KONGO + " Supports: the 58 who left Brussels on 19 January 1961 and were recognised at Teheran; the office at 30 rue Marie de Bourgogne, installed at the Union Miniere's cost; Mr. Marissal's instructions, 'mais ne peut le faire officiellement'; the Belgian officers' own advice to recruit; pressure in the north",
       "UN Security Council, 938th meeting, record. https://digitallibrary.un.org/nanna/record/631187/files/S_PV-938-EN.pdf Supports: the count of 2 November 1960, 114 Belgian officers and 117 other ranks in the gendarmerie and 58 officers in the police",
       "Yearbook of the United Nations 1960, the situation in the Congo. https://www.un.org/depts/dhl/dag/docs/congo60.pdf Supports: Mr. Hammarskjold's request of 8 October 1960 and the refusals of 27 and 28 October",
       "Liberas, 'Patrice Lumumba tussen Congo en Belgie'. https://www.liberas.eu/nl/stories/patrice-lumumba-tussen-congo-en-belgie-de-transfer-naar-en-moord-in-katanga-1960-1965 Supports: Major Weber, landed 10 July 1960, military adviser from 17 July",
       "Carlo Huyghe, Wikipedia (W). https://en.wikipedia.org/wiki/Carlo_Huygh%C3%A9 Supports: the resistance, the Lancasters, his post under Mr. Yav and the Johannesburg office",
       UN_4790 + " Supports: recruiting in Johannesburg and Bulawayo; six-month terms; 100 to 180 pounds a month with danger money",
       DENARD + " Supports: a contract of 6 March 1961, one million francs on death and three-quarters of that for an arm",
       HAMMARSKJOLD + " Supports: the Union Miniere's payments, at least 80 per cent of Katanga's budget",
       TIME_HEART + " Supports: Tshombe's father, the first Congolese franc millionaire, and his village stores",
       "Lubumbashi, Wikipedia (W). https://en.wikipedia.org/wiki/Lubumbashi Supports: the rains, heaviest in January",
       "(The scene is invented: the meeting, every spoken word, and who took which side, of which no record was found. The tariff for a death and an arm is from a contract signed five weeks later.)"])

scene(42, "The Colonel from Nice", ["""
The contract lay on the desk, and the President had read it twice: once for what it said and once for who had written it. The signature was Colonel Roger Trinquier's. The drafting was Mr. Thyssens's and the arithmetic Mr. Kibwe's. Supreme command of the forces of Katanga. Twenty French officers of the Colonel's own choosing. Five years. Three and a half million Katangese francs in compensation, a million and a half of it guaranteed by a bank, and a salary by the month.

The Colonel was fifty-two. He had raised partisans behind the Viet Minh in Indochina, had fought the Battle of Algiers at General Massu's elbow, and had written a book, La Guerre moderne, in which the lessons of both were set out with great clarity. Paris had then posted him to the garrison of Nice, which is what Paris does with clarity.

Mr. Thyssens, a retired clerk of the court whom a French diplomat thought adroit and ambitious, had gone there to fetch him in January. The Armies Minister, Mr. Messmer, was encouraging. The Foreign Minister was furious. "One must go," Mr. Messmer told the Colonel afterwards, "but it will be a little more difficult, that is all."

It was. The Colonel flew in on the twenty-fifth of January. Three days later Colonel Vandewalle, who had served in the Force Publique since 1937, explained matters to him across a map. The Belgian officers would not obey a Frenchman. They would resign in a body. Vandewalle remarked afterwards that his visitor seemed to be seeing the map of Katanga for the first time.
""", """
Now there were two men in the study, and they had not looked at each other since they sat down.

"You wrote to the King yourself," said Thyssens. "On the twelfth of January. You told him you would be obliged to look for help elsewhere. This is elsewhere: twenty officers who have fought this kind of war twice and owe Brussels nothing. With Major Weber you have an army that asks Brussels before it loads."

"With Colonel Trinquier you have twenty officers," said Weber, "and I should be glad of them. You will not have the two hundred and fifty who hold every post in the Gendarmerie above sergeant, because they will have gone home, and they are the ones who know the soldiers' names. He lost one war with distinction, Monsieur le President, and he is on leave from another."

Mr. Kibwe, who had met the Colonel at the airport and seen the contract signed, studied the ceiling. He had lately come to feel that three and a half million francs might be better spent.

There was a third course, and it had arrived the day before. Commandant Roger Faulques was thirty-six, stiff and slender, with a scar on the right temple: Croix de Guerre at twenty, six wounds and eight citations in Indochina. The Belgians asked that any Frenchman who stayed should serve under them. The Colonel refused. Faulques did not.

On the twenty-seventh of January the President had told the Belgians that the Colonel was only looking round, and the Colonel that he was to take command. Both had believed him, and that could not go on.
"""],
      ["It was."],
      [('"The Colonel commands. Tell the Belgians."',
        join(tip("The Belgian officers of the Gendarmerie have promised to resign in a body."),
             "set_country_flag = cm_kat_trinquier", call("lead_trinquier"),
             "add_political_power = -40 add_stability = -0.04"), 20),
       ('"He leaves by the tenth. His officers stay."',
        join(tip("The French officers who stay take service under the Belgian command."),
             "set_country_flag = cm_kat_faulques", call("lead_faulques")), 80)],
      [PICARD + " Supports: Mr. Thyssens's letter and visit; the terms; Mr. Messmer's words and Mr. Couve de Murville's anger; the arrival of 25 January; the President's two versions of 27 January; Colonel Vandewalle's remark of 28 January; the letter to the King of 12 January; Mr. Kibwe at the airport",
       KONGO + " Supports: the note of 1 March 1961 from Mr. Munongo, Mr. Kibwe and Major Weber that the Colonel must leave Katanga by Friday 10 March; the Belgian condition",
       "Chemin de memoire des parachutistes, 'Faulques Roger'. https://www.chemin-de-memoire-parachutistes.org/t5140-faulques-roger-chef-de-bataillon-1er-rep-2eme-rep Supports: 'Trinquier refuse, mais pas Roger Faulques'",
       IRG + " Supports: Faulques, born 14 December 1924, his decorations and wounds",
       DENARD + " Supports: Faulques's bearing and the scar",
       "Frederic Vandewalle, Wikipedia (W). https://en.wikipedia.org/wiki/Fr%C3%A9d%C3%A9ric_Vandewalle Supports: the Force Publique from 1937",
       W_GENDARMERIE + " Supports: about 250 former Force Publique officers in every senior post by January 1961",
       "Roger Faulques, Wikipedia (W). https://fr.wikipedia.org/wiki/Roger_Faulques Supports: his arrival, 28 February 1961, from a Katangese security bulletin",
       "(The scene is invented: the meeting, what Mr. Thyssens and Major Weber say in it, and Mr. Kibwe's change of mind, which is inferred from his signature on the note of 1 March. The words given to Mr. Messmer and Colonel Vandewalle are theirs, translated. Sources disagree on the Colonel's movements in February and on the sum: 3.5 million Katangese francs, or an indemnity of 200,000.)"],
      "KAG", "1961.3.1", "1961.3.31", SECEDED)

LISTS = selector("s43_lists", [
    ("has_country_flag = cm_ledger_sent",
     "The patrols had come with typed lists, unit by unit and station by station. Mr. Kibwe, who had carried a green ledger across town in June, examined the carpet."),
    ("has_country_flag = cm_ledger_denied",
     "The patrols had no lists; the President had seen to that in June. They were going by uniforms and by complexion, which was slower, and gave a man time to find his civilian clothes.")],
    "The patrols were going by uniforms and by complexion, which gave a man time to find his civilian clothes.")

scene(43, "Before Breakfast", ["""
By the time the President had shaved, the State of Katanga had no post office. Two companies of Dogras had taken it at four in the morning, with the wireless station. The Swedes had the transmitter. At five the Irish walked into Gendarmerie headquarters and collected its Belgian officers as they arrived for work, one at a time, like a man picking fruit.

At six Mr. O'Brien of the United Nations and Brigadier Raja met the President on the road, in a convoy of officials coming back from a tour, and went on with him to the residence. Their text was the resolution of 21 February, paragraph A-2, the same as in June: every foreign officer and every mercenary, out of the Congo. The cabinet asked them to stop. They declined. They would, however, wait until eleven for the government's answer, and in the meantime their soldiers passed the morning at bayonet drill where the town could watch.

""" + LISTS + """

Two rumours ran through the town that morning: that the Gendarmerie itself was to be disarmed, and that fifteen hundred of Leopoldville's soldiers were on their way to see to it. Mr. O'Brien had denied the first in writing. Some seventy of the Belgian officers were being allowed to wait in their consulate's building.

"A fortnight ago," said Kimba, "you told the world that we should resist unto death."

"I did not say whose," said Tshombe, and asked what time it was.
""", """
"Then bow, and mean it," said Kimba. "The consuls are meeting now. Mr. Crener of Belgium will offer to send them home himself, every man of every nation, and the United Nations will let him, because it spares them the hunting. Give them all five hundred and the Council has nothing left to resolve about. We keep the Gendarmerie. They have promised in writing not to disarm it."

"We keep its privates." Yav had the rolls by heart: a hundred and forty-two Katangese cadres, and no staff above a battalion. "Bow at noon, by all means, and do it handsomely. But the French officers need not be listening to the wireless. They have men who can be in the bush by eleven. In a month the United Nations will have counted, congratulated itself and stopped looking, and we shall want somebody who can read a map."

"And when they come out of the bush, we have lied to the Security Council."

"We have been lied about there since July. I should like to deserve it."

The draft lay ready on the desk. The government bows to the decisions of the United Nations. It thanked the officers of foreign nationality for their services and their devotion, and it ended: They can rest assured that the government will not forget them. Both ministers had approved that sentence. Each understood it differently.

The President said that he would give his answer at eleven and speak at noon, and that after that he expected to be unwell.
"""],
      ["Eleven o'clock."],
      [('"Every one of them. Let Crener count."',
        join(tip("The foreign officers go home, and whoever commanded them with them. Volunteers under contract are released and what is left of their fee returns to the treasury."),
             quiet(cond(check("cm_case = 2") + " " + check("cm_phase > 0"), call("end_contract")),
                   call("unlead_trinquier"), call("unlead_faulques")),
             "set_country_flag = cm_kat_bowed add_stability = 0.03 add_political_power = 20 add_war_support = -0.05"), 25),
       ('"Bow at noon. Lose the French by eleven."',
        join(tip("The officers who matter go to ground. Of some 440 foreigners, about a hundred will fail to report."),
             "set_country_flag = cm_kat_hid add_political_power = -20 add_war_support = 0.03",
             cond("has_country_flag = cm_ledger_sent",
                  tip("The United Nations has the ledger's names, and knows whom to look for."), "army_experience = -10")), 75)],
      ["Operation Rum Punch, Wikipedia (W). https://en.wikipedia.org/wiki/Operation_Rum_Punch Supports: the hours and the units of the morning; Mr. O'Brien and Brigadier Raja meeting the President at six in a convoy of officials back from a tour; the cabinet's request and the refusal; the answer promised by eleven; the arrests stopped at three",
       "Time, 'Congo: Stillness over Katanga', 1961. https://time.com/archive/6810372/congo-stillness-over-katanga/ Supports: 'between dawn and breakfast'; the bayonet drills; 'unto death' a fortnight before; the 'mild heart attack'",
       "UN Security Council, S/4940/Add.1. https://digitallibrary.un.org/record/631732/files/S_4940_Add.1-EN.pdf Supports: the broadcast of noon, in the President's own words; the written assurance that the gendarmerie would not be disarmed; the 1,500 central troops, denied in the broadcast",
       UN_4940 + " Supports: the Belgian consul's undertaking for all nationalities; about 70 Belgian officers allowed to stay in the consulate building; by 9 September 273 gone, 65 waiting and 104 who failed to report",
       IRG + " Supports: the Irish at gendarmerie headquarters at five",
       YB_1961 + " Supports: 142 Congolese cadres in June 1961; the officers who re-infiltrated afterwards",
       DENARD + " Supports: Commandant Faulques and his volunteers in the forest (as that memoir tells it)",
       "(The scene is invented: every spoken word but the broadcast's, and the argument between Mr. Kimba and Mr. Yav, of which no record was found. Nothing shows that the President ordered anyone hidden, or whether his illness was real.)"],
      "KAG", "1961.8.28", "1961.9.10", SECEDED)

scene(44, "Major Irlandais", ["""
On the Sunday morning Commandant Quinlan walked into Jadotville to ask for his water back. He had a hundred and fifty-six Irishmen dug in outside the town, A Company of the 35th Battalion, sent there a fortnight before at the urgent request of the consuls to protect the Europeans. Since Wednesday he had been attacked by the Gendarmerie, which was officered by other Europeans.

It began at twenty to eight on the thirteenth, during Mass. For four days some six hundred and fifty gendarmes came at the position by turns under two Frenchmen, Mr. de Clary and Mr. Lasimone, while the State's one jet flew over from Kolwezi with two machine-guns and two bombs. Two columns sent to relieve the company were stopped at the bridge over the Lufira. The Irish had five wounded and nobody dead. How many gendarmes died there was never agreed: a hundred and fifty by one count, fifteen by another.

Now there was a truce of a kind. Quinlan found a bar, and the bar was full of mercenaries. Somebody shouted "Major irlandais!" and every man in the room stood up and saluted him. They showed him their wounds. He came away with some crates of mineral water and no promise about the main.

By one o'clock he had been offered an hotel. "This is of course as hostages," he told his battalion by wireless. "We have no food or water."

At about five Mr. Munongo arrived. The Minister of the Interior was thirty-six, of the ruling house of the Bayeke. He gave the company two hours.
""", """
The President could not be asked. A first secretary from Salisbury had collected him at Kipushi that afternoon with two small aeroplanes, and he was sitting in a small room at Ndola airport, waiting for the Secretary-General of the United Nations to come and discuss a cease-fire.

"Let them march out," said de Clary. He was in his fifties and of an old family, and had spent four days failing to take a hill from a company with no water. "Give them their rifles and the road to Elisabethville. My men stood up for their major this morning, Minister. I should find it awkward to lock him in an hotel tonight."

"Your men may stand up for whom they like." Munongo did not raise his voice. "Mr. O'Brien holds two Belgian officers he took in this town. On the road these people are a company again, and I must beat them twice. In an hotel they are a hundred and fifty-six reasons for a cease-fire." On the Friday, by the United Nations' own record, he had sent word that two captured Irish officers would be shot unless the Belgians were freed.

The paper was already drawn. The Irish would be told that their lives would be safeguarded, and that the essential condition was to put the weapons into the hands of our forces. He had added a postscript, in case of doubt: the weapons in question will be guarded by us, of course.

Whatever was decided, he meant to tell the officers of the Gendarmerie and the police that they answered for these men with their heads. He had seen the slope.
"""],
      ["Two hours."],
      [('"Their lives, yes. Their rifles, no."',
        join(tip("The company is held at Jadotville against an exchange of prisoners."),
             "set_country_flag = cm_jadot_held add_political_power = 25 add_war_support = 0.05"), 85),
       ('"Let them march out under arms."',
        join(tip("The company goes back to its battalion, and Katanga keeps nothing to bargain with."),
             "set_country_flag = cm_jadot_freed add_stability = 0.03 add_war_support = -0.03"), 15)],
      [IRG + " Supports: A Company, 156 men, and why it was sent; the attack during Mass; the numbers and leaders of the attackers; the jet from Kolwezi; the Lufira bridge; the bar; the wireless message; Mr. Munongo's two hours; both surrender papers and the postscript; 'responsible by their heads'; the wounded and the disputed dead",
       "UN Security Council, S/4940/Add.3. https://digitallibrary.un.org/record/631734/files/S_4940_Add.3-EN.pdf Supports: Mr. Munongo's message of 15 September about the two captured Irish officers",
       HAMMARSKJOLD + " Supports: the President collected at Kipushi on Sunday 17 September and the small room at Ndola airport",
       DENARD + " Supports: Mr. Munongo's age and family",
       YB_1961 + " Supports: the company sent at the request of the consular corps; the jet fighter",
       "(The scene is invented: only the argument after the bar, that is, what Mr. de Clary and Mr. Munongo say to each other, and that Mr. de Clary asked for the honours of war. The words of the surrender paper, of the wireless message and of the warning to the officers are from the record. In fact the company was held, and was exchanged on 25 October 1961.)"],
      "KAG", "1961.9.17", "1961.9.30", SECEDED + " has_country_flag = cm_kat_hid")

ADD12 = "UN Security Council, S/5053/Add.12, 8 October 1962. https://digitallibrary.un.org/record/540502/files/S_5053_Add.12-EN.pdf"
ADD12A1 = "UN Security Council, S/5053/Add.12/Add.1, 13 November 1962. https://digitallibrary.un.org/record/540504/files/S_5053_Add.12_Add.1-EN.pdf"
ADD15 = "UN Security Council, S/5053/Add.15, 30 January 1963. https://digitallibrary.un.org/record/573111/files/S_5053_Add.15-EN.pdf"
IRL36 = "36th Infantry Battalion in the Congo, unit history (Military Archives, Ireland). https://www.militaryarchives.ie/uploads/documents/36_Inf_Bn_Congo.pdf"
IRL38 = "38th Infantry Battalion in the Congo, unit history (Military Archives, Ireland). https://www.militaryarchives.ie/uploads/documents/38_Inf_Bn_Congo.pdf"
IRL39 = "39th Infantry Battalion in the Congo, unit history (Military Archives, Ireland). https://www.militaryarchives.ie/uploads/documents/39_Inf_Bn_Congo.pdf"
TIME_TWILIGHT = "Time, 'The Congo: Tshombe's Twilight', 25 January 1963. https://time.com/archive/6873311/the-congo-tshombes-twilight/"
TIME_RUBBER = "Time, 'The Congo: The India-Rubber Man', 18 January 1963. https://content.time.com/time/magazine/article/0,9171,874672,00.html"
TIME_DAMS = "Time, on the Union Miniere, 18 January 1963. https://content.time.com/time/magazine/article/0,9171,874715,00.html"
W_GRANDSLAM = "Operation Grandslam, Wikipedia (W). https://en.wikipedia.org/wiki/Operation_Grandslam"
W_SCHRAMME = "Jean Schramme, Wikipedia (W), after C. Othen, Katanga 1960-63, 2015, and E. Kennes and M. Larmer, The Katangese Gendarmes and War in Central Africa, 2016. https://en.wikipedia.org/wiki/Jean_Schramme"
BRUYERE = "Paper of 2014 on the Union Miniere and Katanga's mercenaries. https://francegenocidetutsi.org/fgtshow.php?num=29264"

# The game's own script ends the secession at the first month's check after this day in a historical
# game (common/scripted_effects/IC_scripted_effects.txt, ic_historical_fallbacks_monthly; the engine
# compares hours, so that check is the one of 1 December 1962). In fact Katanga gave way between 14 and
# 21 January 1963. The last two scenes are read in the days before the script acts.
KATANGA_ENDS = "1962.12.1"

scene(45, "The Eighty-Nine", ["""
The list had eighty-nine names and was typed in alphabetical order, which is how one knows that a list has been made for somebody else. It was the roll of the foreign volunteers who would leave Katanga on the eighth of February, and it was to go to the United Nations over the President's signature.

At Kitona, in December, he had put that signature to eight points. He had been haggling ever since over the one that mattered, which would take the white men out of his army.

The army was in no state to spare them. Commandant Faulques and his chief of staff had left Kipushi in January, and possibly the Congo. The French who stayed were at loggerheads with the Belgians. A New Zealand pilot was reported to have gone to the President in December to accuse the Commandant of embezzling the recruiting money; the pilot had crashed four or five aeroplanes and been grounded, so his evidence was felt to cut both ways. The Bank of Katanga was understood to have spent large sums that month in paying men off.

Replacements were harder. A planeload of thirty-two had flown south from Europe in January. Sir Roy Welensky, who was a friend, looked at the visas of twenty-six Frenchmen and a Spaniard and turned them back, and his border guards impounded seventeen hundred pounds of clothing, which was camouflage. Five Belgians with better visas told the reporters that they were professional fighters and took the train north.

"They were described as mechanics," said Yav.

"By whom?"

"By themselves, Excellency. On the forms."
""", """
Mr. Yav's proposal filled one sheet. The eighty-nine would leave on the eighth by the front door, with the United Nations counting. They would come back a few at a time through Ndola and Livingstone, as what the notice in the Depeche de Toulouse had asked for: mechanics, technicians and merchants. Civilian clothes, civil contracts. The airmen could go on the books of Public Works. There was a great deal of work in hand at Kengere, where the airfield was being improved. In a mining town one European in a suit looks much like another.

"Captain Schramme is on the list," said Yav. "A planter, from Bruges. The United Nations put him on an aeroplane for Brussels in September. He came back through Rhodesia with settlers he had recruited there, and in October he took Kisamba. He will leave on the eighth as he left before. His battalion stays where it is, and its wages can stand in the Company's books as civil contracts."

"We signed at Kitona," said Kimba. "If these men go and stay gone, the Council has nothing left to resolve about, and Mr. Adoula must talk to us about money, where we are strong. If they come back as mechanics, the first one arrested with a pay slip in his pocket proves that we lied in December. Next time they will not stop."

Mr. Kibwe had brought a pay slip, as it happened. A sub-lieutenant, Swiss: 21,735 francs a month, 24,000 in danger money, 7,200 for restaurants. "Ninety-six thousand francs for a quarter of a sub-lieutenant," he said. "I have just paid his colleagues to go away. I am now asked to pay them to come back."

The President inquired whether Public Works could really use so many mechanics. Mr. Yav said that it was a large country and the roads were very bad.
"""],
      ["On the forms."],
      [('"Let them go. Then mend the roads, Joseph."',
        join(tip("The eighty-nine leave and come back in civilian clothes. Captain Schramme's Bataillon Leopard is engaged for [?cm_term|0] days at $[?cm_quote|0]M from the treasury."),
             take(2, 1)), 80, CAN_HIRE),
       ('"They go, and they stay gone."',
        join(tip("The volunteers leave Katanga, and nobody is engaged in their place."),
             "add_political_power = 20 add_war_support = -0.03",
             quiet(cond(check("cm_phase = 0"), put("cm_case", 0)))), 20)],
      [ADD12A1 + " Supports: the 89 'volunteers' supposed to have left on 8 February 1962, by the President's letter of 13 February; Captain Schramme on that list, sent to Brussels on 17 September 1961 and soon back, 'playing an important role' in September 1962; the airmen placed under Public Works (by an ordinance of 14 May 1962)",
       ADD12 + " Supports: 'civilian garb and employment'; the notice in the Depeche de Toulouse; the Swiss sub-lieutenant's payroll of 11 January 1962, 96,405 francs for three months; the work at Kengere from January 1962; the pilot's accusation of December 1961 (reported), his crashes and his grounding",
       "Time, 'Congo: Fading Boss', 19 January 1962. https://time.com/archive/6830827/congo-fading-boss Supports: the eight points and the one about mercenaries; the planeload of 32, the 26 Frenchmen and a Spaniard turned back, the 1,700 pounds of camouflage, the five Belgian 'mechanics'",
       IRL36 + " Supports: 15 January 1962, Commandant Faulques and his chief of staff gone from Kipushi; French and Belgians 'at loggerheads'; the Bank of Katanga 'supposed to have spent large sums in paying off mercenaries'",
       W_SCHRAMME + " Supports: the planter from Bruges; the return through Southern Rhodesia with settlers he recruited; Kisamba, October 1961 (his own claim, doubted at the time)",
       BRUYERE + " Supports: the wages of Mr. Schramme's 'Leopard commandos' paid by the Union Miniere under civil contracts (alleged there, after Mr. Denard)",
       W_GENDARMERIE + " Supports: the Kitona declaration of 21 December 1961",
       "(The scene is invented: the meeting, every spoken word, Mr. Yav's sheet and the list's alphabetical order, of which no record was found. Who proposed the civilian cover is not known; the United Nations reported it in use by October 1962. Many of the 89 were reported back by September. The battalion's name is from the title of Mr. Schramme's memoir of 1969.)"])

scene(46, "Whether I Am Here or Not", ["""
On the twenty-eighth of November the President received the American consul and told him, with the patience of a man who has said it before, that Washington was backing a loser, and that he did not mean to be forced into the same rotten canoe.

Mr. Dean had come about the Plan. The Secretary-General proposed that Katanga should share its mining revenue half and half with Leopoldville. Katanga had offered a quarter, or perhaps thirty per cent, of its net revenue. Behind the Plan stood Mr. Spaak with a communique about sanctions, and behind the sanctions, though nobody said so in a drawing-room, an Indian brigade.

The President observed that the people who would lose by sanctions were the Belgian and American shareholders of the Union Miniere. Then he said the rest, and Mr. Dean took it down.

"Every bridge, every road, every plant in Katanga will go into the air. Preparations have been ordered and made. I pledge that these steps will be taken whether I am here to order it or not."

America would then have a relief job on its hands as in defeated Germany. It could feed and clothe the Katangese and repair their industry, or it could leave the United Nations sitting in the middle of a desert. The Katangese, he added, would have more work than ever in rebuilding.

Mr. Dean said several times that his country did not want to make war on Katanga. He cabled that the President had spoken of bridges more than of anything else and had been rather less insistent about the rest, of which the dams at Le Marinel and Delcommune were the most vulnerable and the most important.
""", """
The dams were at Kolwezi, and at the end so was the President. He sat wanly behind a desk in a stucco cottage. Outside were two thousand gendarmes who had found the town's beer, a hundred white volunteers, and a blonde ambulance driver known as Madame Yvette, who went about in paratroop boots and a bush hat with a pistol under her arm.

The preparations had been made. Charges were wired to both dams. Blown, they would loose a flood, carry off a fifth of six hundred million dollars of plant and put out four-fifths of the lights in Katanga. Some of the Company's engineers doubted whether the gendarmes knew enough to bring down a dam. Nobody proposed to find out.

Two men had been at him for a day and a half: Mr. Houard, Belgium's consul general at Salisbury, and Mr. Van Roey of the National Bank of Katanga. "The Company has paid this State thirty to forty million dollars a year," said Van Roey. "It will go on paying somebody. I should like there to be something left to pay on." He did not add that the Company's man from Brussels was in Leopoldville that week, settling to pay its export earnings to the central government, or that he had sat in as an observer. Kolwezi was not to hear of it while Kolwezi was wired.

"The amnesty of the twenty-sixth still stands," said Houard. "It covers a President. I doubt that it was drafted with a flood in mind."

"You have done nothing for us," said Kimba.

Mr. Denard of the volunteers, a Bordelais of thirty-three, is said to have proposed that the Nzilo dam should go as they left, by way of a signature. And there was the last clause of the pledge. The men at the switches had taken the President at his word, and he had told Mr. Dean that he could not stop them if he wanted to.
"""],
      ["And the dams?"],
      [('"That would be criminally irresponsible."',
        join(tip("The charges are lifted, and the dams and the works at Kolwezi are handed over whole."),
             "add_stability = 0.03 add_war_support = -0.05", then(47, 1)), 85),
       ('"I pledged it. Whether I am here or not."',
        join(tip("The dams go, and with them half the ore of Lualaba, whoever holds it afterwards."),
             "set_global_flag = cm_kolwezi_blown",
             "add_resource = { type = chromium amount = -116 state = 1430 }",
             "add_resource = { type = aluminium amount = -26 state = 1430 }",
             "add_resource = { type = steel amount = -21 state = 1430 }",
             "add_stability = -0.05 add_war_support = 0.03", then(47, 1)), 15)],
      ["Foreign Relations of the United States 1961-1963, XX, document 341, Elisabethville to State, 28 November 1962. https://history.state.gov/historicaldocuments/frus1961-63v20/d341 Supports: the whole of the conversation with Mr. Dean, the President's words as the consul recorded them, and the consul's comment on the bridges and the two dams",
       "Foreign Relations of the United States 1961-1963, XX, document 346, 30 November 1962. https://history.state.gov/historicaldocuments/frus1961-63v20/d346 Supports: 'he could not stop them if he wanted to'",
       "UN Security Council, S/5053/Add.13, November 1962. https://digitallibrary.un.org/record/540506/files/S_5053_Add.13-EN.pdf Supports: the fifty-fifty rule of the Plan and Katanga's offer of 25 to 30 per cent of its net revenue",
       TIME_TWILIGHT + " Supports: the stucco cottage; Mr. Houard and Mr. Van Roey and their 36 hours; Mr. Kimba's 'You have done nothing for us', said when Mr. Houard was put out of Katanga afterwards",
       TIME_RUBBER + " Supports: the 2,000 gendarmes ('boozy'), the 100 mercenaries and Madame Yvette",
       TIME_DAMS + " Supports: charges wired to two dams; the floods, a fifth of a 600 million dollar investment and 80 per cent of the province's power; the engineers' doubt; 30 to 40 million dollars a year",
       ADD15 + " Supports: the works at Kolwezi 'thoroughly mined' by gendarmes and mercenaries; the Company's agreement of 15 January 1963 to remit its export proceeds, kept secret for fear of sabotage, with Mr. Van Roey as observer; the amnesty of 26 November 1962, confirmed as 'still completely valid'; the charges removed on 21 January 1963",
       W_GRANDSLAM + " Supports: the men at Kolwezi taking the threat seriously; Mr. Denard's proposal about the Nzilo dam and the answer 'criminally irresponsible' (one secondary account)",
       "Bob Denard, Wikipedia (W). https://fr.wikipedia.org/wiki/Bob_Denard Supports: born at Bordeaux, 7 April 1929",
       "(The scene is invented: on its second page, what Mr. Van Roey and Mr. Houard say, and that Mr. Kimba and Mr. Denard spoke in that room. The first page is the record of 28 November 1962. The second is brought forward: the meeting at Kolwezi was held from 12 to 14 January 1963, after the United Nations' advance of 28 December, and the game's own script ends the secession on 1 December 1962. In fact the charges were lifted and the dams were found intact.)"],
      "KAG", before(KATANGA_ENDS, 3), before(KATANGA_ENDS, 1), SECEDED + " has_war = yes is_historical_focus_on = yes")

TERMS = selector("s47_terms", [
    ("has_global_flag = cm_kolwezi_blown", "The document no longer mentioned the dams.")],
    "Such charges as remained were to be lifted at once.")

# Both answers end the foreign officers' service: the men go, by one road or the other.
LEAVE = quiet(cond(check("cm_case = 2") + " " + check("cm_phase > 0"), call("end_contract")),
              call("unlead_trinquier"), call("unlead_faulques"), call("unlead_schramme"))

scene(47, "The Train for Dilolo", ["""
The terms were not unkind. The United Nations would enter Kolwezi on a day agreed. The gendarmes would keep their uniforms and would not be prisoners of war. Their arms would go into one dump, under fifty of their own men, with the United Nations in control of it. The President might keep a guard of company strength at his residence, with rifles. """ + TERMS + """

General Muke had read them twice. Every gendarme was offered his own rank in the national army, and the General, who was Commander-in-Chief, did not see what else was on offer. Two thousand rifles and sub-machine-guns lay stacked at the airfield. When the United Nations came to inspect them and cart them to Camp Ruwe, it found one in a hundred loaded.

The air force took it harder. "If you had only given us four more weeks," one of the losers told the United Nations afterwards, "so that we could have got the Mustangs ready." Some fifteen aircraft were already on fields in Angola, for the next time.

And there was the train. It stood in the station, made up for Dilolo, which is the one place where road and rail cross the Kasai into Angola. A hundred and thirty of the volunteers were for it, by one count, and Madame Yvette with them. The heavy weapons were believed to be aboard already. Lisbon would say, when asked, that everybody had been disarmed and interned.

"And the gendarmes?" asked the President.

"That," said Captain Schramme, "is what I came about."
""", """
He was thirty-three, a planter who had come to the Congo at eighteen and called himself a white African. The United Nations had once expelled him, as he put it, on the basis of the colour of his skin. He did not intend to see Bruges twice.

"Give me four hundred of them, with their arms, on that train. Feed them and pay them on the other side of the Kasai, and keep them in companies. The United Nations is nearly bankrupt, Monsieur le President. It will go home. On that day a man with an army across a river is a statesman. Without one he is a gentleman living in an hotel."

"With one he is a man with a payroll and no revenue," said Kibwe. "The gendarmes have had some months' pay in advance. That was to keep them quiet. It was not to keep them in Portugal. An army abroad writes letters, and they are all about its wages."

General Muke had stayed by the door. "Take four hundred to Angola and the rest of mine are suspects. Leopoldville has offered my men their ranks. It will not go on offering them to the brothers of deserters. Pay the foreigners what they are owed, Excellency, and let them go home through Angola like tourists. The men are Katangese. They can be Katangese here."

"They are offered their ranks," said Schramme. "One in ten will go in and take them. The rest will bury their rifles and wait to see who pays."

At Pumpi, forty miles up the road, an Indian brigadier was laying four folding tables with tea, peanut-butter sandwiches and Simba beer, for nine the next morning. The President had already decided not to attend.
"""],
      ["The gendarmes."],
      [('"Four hundred, Captain. In companies."',
        join(tip("The volunteers and some four hundred gendarmes cross into Angola under Captain Schramme and are kept together there. If Mr. Tshombe ever governs at Leopoldville, they march back with him."),
             LEAVE, "set_global_flag = cm_kat_angola"), 80),
       ('"Pay them off. The men stay with Muke."',
        join(tip("The volunteers are paid off and go home through Angola. The Gendarmerie stacks its arms and is offered its ranks in the national army."),
             LEAVE, "set_global_flag = cm_kat_paid"), 20)],
      [ADD15 + " Supports: the terms of 17 January 1963; the mercenaries reported gone by train for Dilolo; Portugal's 'disarmed and interned'; the arms dump at Camp Ruwe",
       "UN Security Council, S/5428/Add.2, 16 March 1964. https://digitallibrary.un.org/record/607373/files/S_5428_Add.2-EN.pdf Supports: 130 mercenaries and 200 gendarmes from Kolwezi to Dilolo and into Angola, 100 then repatriated; the camps of 1964, which Lisbon called 'devoid of foundation'",
       W_SCHRAMME + " Supports: about 400 gendarmes led into Angola in January and February 1963; the planter who came out at eighteen, 'un Africain blanc'; 'expelled on the basis of the color of our skin', his words of 1969",
       ADD12A1 + " Supports: Captain Schramme, born at Bruges in March 1929",
       IRL38 + " Supports: 2,000 rifles and sub-machine-guns inspected at Kolwezi airport and moved to Camp Ruwe, one per cent of them loaded",
       IRL39 + " Supports: Dilolo, the only road and rail crossing of the Kasai; the heavy weapons thought to have gone by rail; ranks kept in the national army, General Muke among those who took them, and fewer than one man in ten who followed",
       "W. Dorn, 'The UN's First Air Force', Journal of Military History, 2013. https://www.walterdorn.net/pdf/AirForceInCongo-ONUC_Dorn_JMH_Oct2013.pdf Supports: the Mustangs and the four weeks; some fifteen aircraft on Angolan airfields",
       "Time, 'The Congo: Tea & Harmony', 1963. https://content.time.com/time/subscriber/article/0,33009,829759,00.html Supports: the tables at Pumpi; the President's absence; the arms stacked at a depot; Madame Yvette and some 75 mercenaries (not 130) making for the Angolan border",
       "Foreign Relations of the United States 1961-1963, XX, document 417, March 1963. https://history.state.gov/historicaldocuments/frus1961-63v20/d417 Supports: 8,000 armed gendarmes at large, 'paid for some months in advance'",
       TIME_TWILIGHT + " Supports: the United Nations 'close to bankruptcy'",
       "UN General Assembly, Fourth Committee, 1493rd meeting, 27 November 1963. https://digitallibrary.un.org/record/810799/files/A_C.4_SR.1493-EN.pdf Supports: Mr. Roberto's charge of companies in Angola under 'a certain Major Schramme', and the letters about unpaid wages",
       "Time, 'The Congo: The Black Eagle & Other Birds', 31 July 1964. https://content.time.com/time/magazine/article/0,9171,873972,00.html Supports: what the first answer sets off: 2,000 men waiting in Angola under white officers, paid regularly, when Mr. Tshombe became Premier",
       "(The scene is invented: the meeting, every spoken word but the airman's, and the parts given to General Muke and Mr. Kibwe. No account of the crossing by anyone who saw it was found; that the President named Mr. Schramme to command in exile rests on Wikipedia alone. The scene is brought forward with the one before it: in fact the terms were signed on 17 January 1963 and Kolwezi was entered on the 21st.)"])

# Mr. Tshombe is Premier at Leopoldville (July 1964): the men kept in Angola come back with him.
later("DOC", "has_global_flag = cm_kat_angola has_completed_focus = DOC_PM_Tshombe", "cm_kat_returned",
      "add_manpower = 2000", "army_experience = 10")
