# Ledger: 50s_Formosa

## Shared-file edits

All in `Cold War Iron Curtain/localisation/english/CHI_focus_l_english.yml` (where this tree's focus loc lives; not owned). Replace each whole line.

### 1. CHI_Elections_of_1954_desc (line 215)
- old: ` CHI_Elections_of_1954_desc:0 "The general elections of 1954 are hotly contested between the Democratic People's Party, the Taiwanese Communist Party, and the Chinese Democratic Socialist Party. The people will speak with their votes!"`
- new: ` CHI_Elections_of_1954_desc:0 "Formosa goes to the polls for the first time as a state of its own. The Democratic Progressive Party, the Taiwanese Communist Party and the China Democratic Socialist Party compete for an electorate that until recently could not vote freely at all."`
- reason: wrong party name ("Democratic People's Party"); the event options name the Democratic Progressive Party.

### 2. CHI_Elections_of_1958_desc (line 217)
- old: ` CHI_Elections_of_1958_desc:0 "The general elections of 1958 are hotly contested between the Democratic People's Party, the Taiwanese Communist Party, and the Chinese Democratic Socialist Party. The people will speak with their votes!"`
- new: ` CHI_Elections_of_1958_desc:0 "Four years on, the voters judge the first Formosan government. The Democratic Progressive Party, the Taiwanese Communist Party and the China Democratic Socialist Party fight again for the Legislative Yuan, and the incumbents run on their record."`
- reason: same wrong party name; the 1958 event now favours the 1954 winner for the AI.

### 3. CHI_Taiwanese_Communist_Party_Victory_desc (line 481)
- old: ` CHI_Taiwanese_Communist_Party_Victory_desc:0 "The Taiwanese Communist Party has won the 1954 election! The Taiwanese Communist Party is known for...well...communism."`
- new: ` CHI_Taiwanese_Communist_Party_Victory_desc:0 "The Taiwanese Communist Party, heir to Xie Xuehong's underground of the 1920s and 1947, has won the 1954 election. It promises land, unions and welfare, and insists that Formosan socialism will answer to neither Peking nor Taipei's old masters."`
- reason: joke placeholder text.

### 4. CHI_Taiwanese_Communist_Party_Victory_58_desc (line 565)
- old: ` CHI_Taiwanese_Communist_Party_Victory_58_desc:0 "The Taiwanese Communist Party has won the 1958 election! The Taiwanese Communist Party is known for...well...communism."`
- new: ` CHI_Taiwanese_Communist_Party_Victory_58_desc:0 "The Taiwanese Communist Party has won the 1958 election. Its leaders now look abroad: to the Viet Minh, to Moscow and to the socialist economies of Eastern Europe, while keeping Peking at arm's length."`
- reason: joke placeholder text.

### 5. CHI_China_Democratic_Socialist_Party_Victory_desc (line 527)
- old: ` CHI_China_Democratic_Socialist_Party_Victory_desc:0 "The China Democratic Socialist Party has won the 1958 election! The CDSP is known for center-left leaning democratic socialism, advocating for world peace, individual freedoms, and social welfare systems."`
- new: ` CHI_China_Democratic_Socialist_Party_Victory_desc:0 "The China Democratic Socialist Party has won the 1954 election. The CDSP stands for a centre-left democratic socialism: civil liberties, social insurance and peace in the Strait."`
- reason: the 1954 marker said "1958".

### 6. CHI_Ties_with_North_Korea_desc (line 551)
- old: ` CHI_Ties_with_North_Korea_desc:0 "Now that we have transitioned to a socialist government, we must become friends with the Democratic People's Republic of Korea (DPRK), another great, socialist Asian country, known for economic strength and prosperity!"`
- new: ` CHI_Ties_with_North_Korea_desc:0 "Pyongyang, still rebuilding from the war, is the nearest socialist state that is not Peking. Friendly ties with the Democratic People's Republic of Korea give Formosa a voice among Asia's people's democracies."`
- reason: tone; period voice.

### 7. CHI_Cooperate_with_the_Treaty_Ports_desc (line 537)
- old: ` CHI_Cooperate_with_the_Treaty_Ports_desc:0 "We must continue to cooperate with the treaty ports forced upon us by the Western powers, which will allow us further trade with the rest of the world."`
- new: ` CHI_Cooperate_with_the_Treaty_Ports_desc:0 "Hong Kong and Macau, the last foreign enclaves on the China coast, are the gateways through which Formosan goods reach the wider world. Working with their merchants brings capital and orders to Taipei."`
- reason: the ports are British Hong Kong (326) and Portuguese Macau (729), not ports forced on Formosa.

## Hooks (created)

| Flag / event | Setter | Reader | Meaning |
|---|---|---|---|
| `CHI_Formosa_DPP_1954` / `_TCP_1954` / `_CDSP_1954` | 1954 election marker focuses | `Taiwan_Elections.2` AI weight | party that won 1954 |
| `CHI_Formosa_DPP_1958` / `_TCP_1958` / `_CDSP_1958` | 1958 election marker focuses | none yet (for a future 1960s Formosa tree) | party that won 1958 |
| `CHI_Formosa_USA_aid_accepted` / `_declined` | `Formosa.20` (USA) | none yet | US recognised / refused Formosa |
| `CHI_Formosa_JAP_normalized` / `_declined` | `Formosa.21` (JAP) | `CHI_Japanese_Investments` | Japan restored relations |
| `CHI_Formosa_INO_trade_signed` / `_declined` | `Formosa.22` (INO) | none yet | trade treaty answer |
| `CHI_Formosa_SOV_aligned` / `_declined` | `Formosa.23` (SOV) | none yet | Soviet sphere answer |
| `CHI_Formosa_COMECON_requested` | `CHI_Join_COMECON` | `Formosa.23` | accept also joins COMECON |

## Hooks (wanted)
- USA / JAP / SOV trees could react to `Formosa_Revolution` (existing flag) instead of only answering request events.
