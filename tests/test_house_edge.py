"""Run with: python3 -m unittest discover -s tests -v"""
import csv
import json
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from house_edge import baccarat, craps, roulette, sicbo, three_card_poker  # noqa: E402
import build  # noqa: E402


def edge_of(rows, bet, variant=None):
    for r in rows:
        if r.bet == bet and (variant is None or r.variant == variant):
            return r.edge
    raise KeyError(bet)


class Roulette(unittest.TestCase):
    def test_every_inside_and_outside_bet_costs_the_same(self):
        rows = roulette.rows()
        single = {r.edge for r in rows if r.variant.startswith("European")}
        self.assertEqual(single, {F(1, 37)})
        double = {r.edge for r in rows if r.variant.startswith("American") and "five" not in r.bet}
        self.assertEqual(double, {F(1, 19)})

    def test_first_five_and_zero_rules(self):
        rows = roulette.rows()
        self.assertEqual(edge_of(rows, "First five (0, 00, 1, 2, 3)"), F(3, 38))
        self.assertEqual(edge_of(rows, "Even-money bet with la partage"), F(1, 74))
        self.assertEqual(edge_of(rows, "Even-money bet with en prison"), F(19, 1369))


class Craps(unittest.TestCase):
    def setUp(self):
        self.rows = craps.rows()

    def test_line_bets(self):
        self.assertEqual(edge_of(self.rows, "Pass line / come"), F(7, 495))
        self.assertEqual(edge_of(self.rows, "Don't pass / don't come (bar 12)"), F(3, 220))

    def test_place_buy_lay_and_props(self):
        self.assertEqual(edge_of(self.rows, "Place to win 6 or 8"), F(1, 66))
        self.assertEqual(edge_of(self.rows, "Place to win 4 or 10"), F(1, 15))
        self.assertEqual(edge_of(self.rows, "Buy 4 or 10, 5% commission on wins only"), F(1, 60))
        self.assertEqual(edge_of(self.rows, "Lay 4 or 10, 5% of the win paid up front"), F(1, 41))
        self.assertEqual(edge_of(self.rows, "Field (2 and 12 pay 2 to 1)"), F(1, 18))
        self.assertEqual(edge_of(self.rows, "Any seven"), F(1, 6))
        self.assertEqual(edge_of(self.rows, "Horn (2, 3, 11, 12 in four parts)"), F(1, 8))

    def test_odds(self):
        self.assertEqual(edge_of(self.rows, "Free odds behind pass/come on 6 or 8"), 0)
        self.assertAlmostEqual(float(edge_of(self.rows, "Pass line with 3-4-5x odds")), 0.0037, places=4)

    def test_fire_bet_distribution_sums_to_one(self):
        self.assertEqual(sum(craps.fire_bet_distribution().values()), 1)


class SicBo(unittest.TestCase):
    def test_small_big_and_paytable_b(self):
        rows = sicbo.rows()
        self.assertEqual(edge_of(rows, "Small (4-10)", "Paytable A"), F(1, 36))
        self.assertEqual(edge_of(rows, "Two-dice combination (e.g. 1 and 2)", "Paytable B"), F(1, 36))
        self.assertEqual(edge_of(rows, "Single number (one of a kind)", "Paytable B"), F(1, 27))


class Baccarat(unittest.TestCase):
    def test_eight_deck_counts(self):
        counts = baccarat.outcome_counts(8)
        total = sum(counts.values())
        self.assertEqual(total, 416 * 415 * 414 * 413 * 412 * 411)
        banker = sum(v for k, v in counts.items() if k[1] > k[0])
        player = sum(v for k, v in counts.items() if k[0] > k[1])
        self.assertEqual(banker, 2_292_252_566_437_888)
        self.assertEqual(player, 2_230_518_282_592_256)
        self.assertEqual(total - banker - player, 475_627_426_473_216)

    def test_edges(self):
        rows = baccarat.rows((8,))
        self.assertAlmostEqual(float(edge_of(rows, "Banker", "8 decks")), 0.010579, places=6)
        self.assertAlmostEqual(float(edge_of(rows, "Player", "8 decks")), 0.012351, places=6)


class ThreeCardPoker(unittest.TestCase):
    def test_pair_plus_and_ante(self):
        rows = three_card_poker.rows()
        pp = {r.variant: r.edge for r in rows if r.bet == "Pair Plus"}
        self.assertEqual(pp["Pair Plus paytable D"], F(128, 5525))
        ante = edge_of(rows, "Ante and Play", "Ante bonus paytable A")
        self.assertAlmostEqual(float(ante), 0.033730, places=6)


class Blackjack(unittest.TestCase):
    def test_six_deck_s17_das_matches_engine_reference(self):
        data = json.loads((ROOT / "data" / "blackjack_edges.json").read_text())
        for item in data:
            r = item["rules"]
            if (r["decks"], r["hitSoft17"], r["doubleAfterSplit"], r["lateSurrender"],
                    r["blackjackPays"], r["doubleOn"]) == (6, False, True, False, 1.5, "any"):
                self.assertAlmostEqual(item["house_edge"], 0.004026, places=6)
                return
        self.fail("6D S17 DAS row missing")


class Dataset(unittest.TestCase):
    def test_files_match_a_fresh_build(self):
        fresh = build.all_rows()
        with open(ROOT / "data" / "house_edge.csv", newline="") as f:
            on_disk = list(csv.DictReader(f))
        self.assertEqual(len(fresh), len(on_disk))
        for a, b in zip(fresh, on_disk):
            self.assertEqual(a["id"], b["id"])
            self.assertAlmostEqual(a["house_edge"], float(b["house_edge"]), places=8)
        self.assertEqual(json.loads((ROOT / "data" / "house_edge.json").read_text()), fresh)

    def test_sign_of_every_edge(self):
        for r in build.all_rows():
            if "odds" in r["bet"].lower() and "with" not in r["bet"]:
                self.assertEqual(r["house_edge"], 0)
            elif r["variant"] == "1D S17 DAS 3:2":
                # single deck, S17, 3 to 2: the first hand off a full deck favours the player
                self.assertLess(r["house_edge"], 0)
            else:
                self.assertGreater(r["house_edge"], 0, r["bet"])


if __name__ == "__main__":
    unittest.main()
