"""Blackjack: whole-game house edge per rule set (exact recursion, computed by
scripts/blackjack_edges.mjs with the blackjack-calculator engine) and the
insurance bet (exact fraction)."""
import json
from fractions import Fraction as F
from pathlib import Path
from .common import Row

DATA = Path(__file__).resolve().parent.parent / "data" / "blackjack_edges.json"


def describe(r):
    parts = [f"{r['decks']} deck{'s' if r['decks'] > 1 else ''}",
             "dealer hits soft 17" if r["hitSoft17"] else "dealer stands on soft 17",
             "dealer peeks", "double any two cards" if r["doubleOn"] == "any" else f"double on {r['doubleOn']} only",
             "double after split" if r["doubleAfterSplit"] else "no double after split",
             f"split to {r['maxSplitHands']} hands",
             "resplit aces" if r["resplitAces"] else "no resplit aces",
             "late surrender" if r["lateSurrender"] else "no surrender",
             "blackjack pays 3 to 2" if r["blackjackPays"] == 1.5 else "blackjack pays 6 to 5"]
    return ", ".join(parts)


def short(r):
    s = f"{r['decks']}D {'H17' if r['hitSoft17'] else 'S17'} {'DAS' if r['doubleAfterSplit'] else 'no DAS'}"
    if r["doubleOn"] != "any":
        s += f" D{r['doubleOn']}"
    if r["lateSurrender"]:
        s += " LS"
    s += " 3:2" if r["blackjackPays"] == 1.5 else " 6:5"
    return s


def rows():
    out = []
    for item in json.loads(DATA.read_text()):
        r = item["rules"]
        out.append(Row("Blackjack", short(r), "Main bet, best play for each hand",
                       "1 to 1; blackjack " + ("3 to 2" if r["blackjackPays"] == 1.5 else "6 to 5"),
                       item["house_edge"], "per initial bet", describe(r),
                       "exact recursion over the shoe, best action per two-card hand and upcard (blackjack-calculator)",
                       "bj_engine"))
    for decks in (1, 2, 6, 8):
        tens, cards = 16 * decks, 52 * decks - 1
        p = F(tens, cards)
        e = -(p * 2 - (1 - p))
        out.append(Row("Blackjack", f"{decks}D", "Insurance", "2 to 1", e, "per insurance bet",
                       "dealer shows an ace; only the ace is removed from the shoe",
                       "exact fraction", "", p))
    return out
