"Minimal extension of the isolated Union overlays. Do not install in a campaign."""
import argparse
from pathlib import Path

from native_union import render


def order(start, act, probe):
    # The 1980 fixture renews with three members. Ukraine left before the
    # later liquidation, so it cannot join the five-party inheritance table.
    if start == 1980:
        act(11, "SOV = { cwic92_review = yes cwic92_review = yes cwic92_open_transit = yes }")
        for day in (12, 24):
            probe(day, f"mandate_{day}", 'RUS = { has_government = conservative '
                  'has_country_leader = { name = "Boris Yeltsin" ruling_only = yes } }')
        probe(12, "partial", "SOV = { has_country_flag = cwic92_negotiated has_country_flag = cwic92_partial } "
              "UKR = { cwic92_separate_republic = yes has_country_flag = cwic92_union_invite } "
              "BLR = { cwic92_separate_republic = no } cwic92_russian_succession = no")
        probe(13, "foreign_review", "USA = { has_country_flag = cwic92_briefed } "
              "PRC = { has_country_flag = cwic92_briefed }")
        act(22, "RUS = { cwic92_review = yes cwic92_lisbon = yes }")
        probe(24, "excluded_heir", "has_global_flag = cwic92_successor_review cwic92_lisbon_table = no "
              "UKR = { NOT = { has_country_flag = cwic92_lisbon_asked } }")
        end = 34
    else:
        # Use the original 1949 dissolution, real AI invitations and the
        # actual conference rounds. Only the dates are compressed.
        act(15, "RUS = { cwic92_review = yes cwic92_review = yes cwic92_minsk = yes }")
        probe(16, "breakup", "RUS = { has_country_flag = cwic92_breakup cwic92_cis_partner = yes } "
              "cwic92_lisbon_table = yes USA = { has_country_flag = cwic92_briefed }")
        act(16, "RUS = { cwic92_minsk = yes cwic92_invite_defence = yes cwic92_lisbon = yes }")
        probe(17, "staff", "has_global_flag = CIS_united_forces_formed RUS = { has_idea = cwic92_liaison }")
        probe(17, "invitations", "KAZ = { has_country_flag = cwic80_tashkent_signatory } "
              "UKR = { NOT = { has_country_flag = cwic80_seen_tashkent_signature } }")
        act(17, "RUS = { cwic92_guarantees = yes cwic92_lisbon = yes }")
        probe(18, "guarantees", "has_global_flag = CSTO_tashkent_treaty_signed "
              "KAZ = { has_guaranteed = RUS is_guaranteed_by = RUS }")
        probe(18, "lisbon", "has_global_flag = CIS_lisbon_protocol_signed")
        act(18, "RUS = { cwic92_budapest = yes cwic92_renew = yes }")
        act(19, "RUS = { cwic92_budapest = yes cwic92_expiry = yes }")
        probe(20, "assurances", "has_global_flag = CIS_budapest_memorandum_signed "
              "UKR = { has_idea = CIS_budapest_memorandum_guarantee } "
              "BLR = { has_country_flag = cwic92_assured } KAZ = { has_country_flag = cwic92_assured }")
        probe(20, "renewal", "KAZ = { has_country_flag = cwic92_extended has_guaranteed = RUS } "
              "UZB = { has_country_flag = cwic92_lapse NOT = { has_guaranteed = RUS } NOT = { is_guaranteed_by = RUS } }")
        end = 21
    act(end, 'log = "CWIC92_TEST|END"')


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--start", choices=(1949, 1980), type=int, required=True)
    args = cli.parse_args()
    args.output.write_text(render(args.start, order), encoding="utf-8")
