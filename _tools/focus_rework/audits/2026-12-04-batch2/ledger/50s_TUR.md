# Ledger: 50s_TUR

## Shared-file edits

none (no shared file was edited).

## Wanted edits / hooks for other owners

1. `events/Turkey_new.txt` `TUR_Elections.1` (not owned): it sets `DP_victory_1950` / `CHP_victory_1950`. The focus `TUR_1950_General_Elections` now unlocks on those flags (or after 1950.6.1). Optional: add `complete_national_focus = TUR_1950_General_Elections` to each option so the result applies at once.
2. `GRE_Cyprus_Question_50s.txt` / Greek Cyprus events (GRE family): `eoka_insurgency` / `tmt_insurgency` are set in GRE scope, but the decisions and TUR's `TUR_aid_tmt_*` read `ENG.tmt_insurgency`. Set them in ENG scope (or fire `CYP_INSURGENCY.1` to ENG from `GRE_UN_rejects`).
3. `America_1950s_Expansion.txt` `USA_50s_Invite_Turkey`: could read `TUR_applied_to_NATO` (set by Join the North Atlantic Treaty) and `TUR_Korean_Brigade_Sent` (has_country_flag on TUR) to weight or unlock the invitation.
4a. Flags set but not yet read by any other file (hooks for USA/IRQ/GRE/ISR owners): `TUR_applied_to_NATO`, `TUR_Korean_Brigade_Sent`, `TUR_proposed_baghdad_pact`, `TUR_Baghdad_Pact_Refused`, `TUR_US_alignment_refused` (read only by TUR_us_arms_closed), `TUR_US_bases_refused`, `TUR_Peripheral_Pact_Signed`, `TUR_Peripheral_Pact_Refused`, `TUR_recognized_TMT`, `TUR_legation_in_israel`, `TUR_downgraded_israel_ties`, `TUR_asserted_sovereignty`. `TUR_US_bases_agreed` is now read by Treaties of Cooperation.
4. New country flags other trees can read on TUR: `TUR_applied_to_NATO`, `TUR_Korean_Brigade_Sent`, `TUR_proposed_baghdad_pact`, `TUR_Baghdad_Pact_Signed`, `TUR_Baghdad_Pact_Refused`, `TUR_US_alignment_accepted`, `TUR_US_bases_agreed`, `TUR_Peripheral_Pact_Signed`, `TUR_recognized_TMT`, `TUR_legation_in_israel`, `TUR_downgraded_israel_ties`, `TUR_asserted_sovereignty`.
5. IRQ family (`50s_IRQ.txt` IRQ_founding_of_the_baghdad_pact) adds CENTO_member to TUR directly; TUR's own focus detects an existing pact and joins without a second offer, so no conflict.
6. `common/ideas/New_Ideologies_Ideas.txt`: the Turkish ladders (Military_Unease, Divided_National_Assembly, Free_Market_Economy*) have no Free_Market_Economy1 level; not touched.
