"""Build data/house_edge.csv and data/house_edge.json from the game modules.
Usage: python3 scripts/build.py"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from house_edge import baccarat, blackjack, craps, roulette, sicbo, three_card_poker  # noqa: E402
from house_edge.common import FIELDS  # noqa: E402

MODULES = [blackjack, roulette, craps, baccarat, sicbo, three_card_poker]
PREFIX = {"Blackjack": "bj", "Roulette": "rl", "Craps": "cr", "Baccarat": "bc",
          "Sic bo": "sb", "Three Card Poker": "tcp"}


def all_rows():
    rows = []
    for m in MODULES:
        rows.extend(m.rows())
    counters = {}
    for r in rows:
        p = PREFIX[r.game]
        counters[p] = counters.get(p, 0) + 1
        r.id = f"{p}-{counters[p]:03d}"
    return [r.as_dict() for r in rows]


def main():
    rows = all_rows()
    data = ROOT / "data"
    with open(data / "house_edge.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (data / "house_edge.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    games = {}
    for r in rows:
        games[r["game"]] = games.get(r["game"], 0) + 1
    print(f"{len(rows)} bets written to data/house_edge.csv and data/house_edge.json")
    for g, n in games.items():
        # free odds (edge 0) cannot be bet on their own, so they are left out of the summary
        low = min((r for r in rows if r["game"] == g and r["house_edge"] != 0), key=lambda r: r["house_edge"])
        print(f"  {g:17} {n:3} bets, lowest edge {low['house_edge_pct']:.4f}% ({low['bet']}, {low['variant']})")


if __name__ == "__main__":
    main()
