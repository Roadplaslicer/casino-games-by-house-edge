"""Draw assets/house-edge-chart.svg from data/house_edge.json (stdlib only).
Usage: python3 scripts/chart.py"""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PICK = [  # (game, variant, bet, label)
    ("Blackjack", "6D S17 DAS 3:2", None, "Blackjack, 6 decks S17, 3 to 2"),
    ("Craps", "Standard", "Don't pass / don't come (bar 12)", "Craps, don't pass"),
    ("Baccarat", "8 decks", "Banker", "Baccarat, Banker"),
    ("Baccarat", "8 decks", "Player", "Baccarat, Player"),
    ("Roulette", "French, single zero", "Even-money bet with la partage", "Roulette, even money with la partage"),
    ("Craps", "Standard", "Pass line / come", "Craps, pass line"),
    ("Craps", "Standard", "Place to win 6 or 8", "Craps, place 6 or 8"),
    ("Blackjack", "6D S17 DAS 6:5", None, "Blackjack, 6 decks S17, 6 to 5"),
    ("Three Card Poker", "Pair Plus paytable D", None, "Three Card Poker, Pair Plus 40/30/6/4/1"),
    ("Roulette", "European, single zero (37 pockets)", "Straight up", "Roulette, single zero, any bet"),
    ("Sic bo", "Paytable A", "Small (4-10)", "Sic bo, small or big"),
    ("Three Card Poker", "Ante bonus paytable A", None, "Three Card Poker, Ante and Play"),
    ("Roulette", "American, double zero (38 pockets)", "Straight up", "Roulette, double zero, any bet"),
    ("Craps", "Standard", "Field (2 and 12 pay 2 to 1)", "Craps, field"),
    ("Roulette", "American, double zero (38 pockets)", "First five (0, 00, 1, 2, 3)", "Roulette, first five"),
    ("Blackjack", "6D", "Insurance", "Blackjack, insurance"),
    ("Craps", "Standard", "Hard 6", "Craps, hard 6 or 8"),
    ("Baccarat", "8 decks", "Tie", "Baccarat, tie at 8 to 1"),
    ("Craps", "Standard", "Any seven", "Craps, any seven"),
]
COLORS = {"Blackjack": "#1F6F50", "Craps": "#B5452B", "Baccarat": "#D9A62E", "Roulette": "#2B2A26",
          "Sic bo": "#7A5C3E", "Three Card Poker": "#4F7F9A"}


def pick(rows):
    out = []
    for game, variant, bet, label in PICK:
        cands = [r for r in rows if r["game"] == game and r["variant"] == variant and (bet is None or r["bet"] == bet)]
        if bet == "Tie":
            cands = [r for r in cands if r["payout"] == "8 to 1"]
        out.append((label, game, cands[0]["house_edge_pct"]))
    return sorted(out, key=lambda t: t[2])


def main():
    rows = json.loads((ROOT / "data" / "house_edge.json").read_text())
    items = pick(rows)
    w, left, bar_h, gap, top = 960, 330, 22, 8, 50
    scale = (w - left - 90) / max(v for *_, v in items)
    h = top + len(items) * (bar_h + gap) + 30
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
           'font-family="Helvetica, Arial, sans-serif" font-size="13">',
           f'<rect width="{w}" height="{h}" fill="#F6F2E8"/>',
           '<text x="20" y="30" font-size="16" font-weight="bold" fill="#2B2A26">House edge of selected casino bets, % of each bet</text>']
    for i, (label, game, v) in enumerate(items):
        y = top + i * (bar_h + gap)
        out.append(f'<text x="{left - 10}" y="{y + 15}" text-anchor="end" fill="#2B2A26">{escape(label)}</text>')
        out.append(f'<rect x="{left}" y="{y}" width="{max(v * scale, 1):.1f}" height="{bar_h}" rx="3" fill="{COLORS[game]}"/>')
        out.append(f'<text x="{left + v * scale + 6:.1f}" y="{y + 15}" fill="#2B2A26">{v:.2f}%</text>')
    out.append(f'<text x="20" y="{h - 10}" font-size="11" fill="#6b665c">Source: data/house_edge.json in this repository</text>')
    out.append("</svg>")
    (ROOT / "assets" / "house-edge-chart.svg").write_text("\n".join(out) + "\n")
    for label, _, v in items:
        print(f"{v:8.4f}%  {label}")


if __name__ == "__main__":
    main()
