# Casino Games by House Edge

Ranked by house edge, the cheapest casino games are blackjack with good rules (0.40% with six decks, dealer standing on soft 17, 3 to 2 blackjacks), craps line bets (1.36% to 1.41%, close to zero once free odds are added) and baccarat on Banker (1.06%) or Player (1.24%). Single-zero roulette costs 2.70% on every bet and double-zero roulette 5.26%. The one-roll bets in the middle of a craps table cost 11% to 17%, and sic bo bets on triples between 11% and 31%.

This repository is the dataset behind those numbers, 173 bets from blackjack, roulette, craps, baccarat, sic bo and Three Card Poker in one CSV and one JSON file. Each row carries the rules it assumes and the regulator paytable its payout comes from, and every edge is recomputed by the scripts here, most of them as exact fractions.

![Casino games by house edge: a roulette wheel, a die, two cards and a rising bar chart](assets/banner.webp)

18+. A house edge is the average cost of a bet over many rounds. No number in this file is a way to beat a game. If gambling stops being fun, free confidential help is available at [Gambling Therapy](https://www.gamblingtherapy.org/).

Updated 14 December 2026.

## Casino games ranked by house edge

A cheap standard bet in each game next to an expensive one from the same table, both from `data/house_edge.csv`.

| Game | Cheap bet | Edge | Expensive bet | Edge |
|---|---|---|---|---|
| Blackjack | Main bet, 6 decks, S17, DAS, 3 to 2 | 0.40% | Insurance, 6 decks | 7.40% |
| Craps | Don't pass (bar 12) | 1.36% | Any seven | 16.67% |
| Baccarat | Banker, 8 decks, 5% commission | 1.06% | Tie at 8 to 1 | 14.36% |
| Roulette | Even money with la partage | 1.35% | First five, double zero | 7.89% |
| Three Card Poker | Pair Plus, paytable D | 2.32% | Pair Plus, paytable C | 7.28% |
| Sic bo | Small or big | 2.78% | Total 5, paytable A | 47.22% |

Craps free odds have no edge at all, but you can only make them on top of a line bet, so the table lists the cheapest bet you can make alone. With full 3-4-5x odds behind the pass line the combined edge on everything wagered falls to 0.37%.

Single deck blackjack with S17, double after split and 3 to 2 blackjacks comes out at -0.18% in the file, a small edge for the player on the first hand of a full deck. The same deck with H17 and 6 to 5 blackjacks costs 1.40%.

## Quick start

```bash
git clone https://github.com/Roadplaslicer/casino-games-by-house-edge.git
cd casino-games-by-house-edge
python3 scripts/build.py                     # rebuild data/house_edge.csv and .json
python3 -m unittest discover -s tests -v     # 13 checks
python3 scripts/chart.py                     # redraw assets/house-edge-chart.svg
node scripts/blackjack_edges.mjs             # optional, recomputes the blackjack rows (about 6 minutes)
```

Python 3.9 or later with the standard library only. The blackjack script needs Node 18 or later. `build.py` prints a summary:

```text
173 bets written to data/house_edge.csv and data/house_edge.json
  Blackjack          20 bets, lowest edge -0.1839% (Main bet, best play for each hand, 1D S17 DAS 3:2)
  Roulette           24 bets, lowest edge 1.3514% (Even-money bet with la partage, French, single zero)
  Craps              61 bets, lowest edge 0.0209% (Pass line with 100x odds, Standard)
  Baccarat           18 bets, lowest edge 1.0183% (Banker, EZ Baccarat, 8 decks)
  Sic bo             42 bets, lowest edge 2.7778% (Small (4-10), Paytable A)
  Three Card Poker    8 bets, lowest edge 2.3167% (Pair Plus, Pair Plus paytable D)
```

Load it anywhere:

```python
import csv
rows = list(csv.DictReader(open("data/house_edge.csv")))
cheap = sorted((r for r in rows if r["game"] == "Craps"), key=lambda r: float(r["house_edge"]))
print(cheap[0]["bet"], cheap[0]["house_edge_pct"])
```

## Dataset fields

`data/house_edge.csv` and `data/house_edge.json` hold the same rows. The JSON is a list of objects with these keys.

| Field | Example | Meaning |
|---|---|---|
| `id` | `cr-001` | stable key, game prefix plus number |
| `game` | `Craps` | Blackjack, Roulette, Craps, Baccarat, Sic bo, Three Card Poker |
| `variant` | `Standard`, `Paytable B`, `6D H17 DAS 3:2` | table version, paytable or rule set |
| `bet` | `Pass line / come` | the wager |
| `payout` | `1 to 1` | payout as printed in the rules |
| `house_edge` | `0.01414141` | expected loss per unit, as a fraction |
| `house_edge_pct` | `1.4141` | the same in percent, 4 decimals |
| `exact` | `7/495` | exact fraction when the method is exact, empty for blackjack |
| `win_probability` | `0.49292929` | chance the bet wins, where one number describes it |
| `edge_basis` | `per bet made` | what the edge is divided by |
| `rules` | `12 on the come-out is a push` | assumptions behind the figure |
| `method` | `exact, 36 outcomes` | how it was computed |
| `payout_source` | URL | the regulation that sets the payout, empty for an assumed house rule |

The basis matters for a few bets. Don't pass costs 1.36% per bet made and 1.40% if pushes on 12 are left out, and both rows are in the file. Hardways, place and buy bets are priced per bet resolved, because they stay up until a decision. Three Card Poker Ante and Play is per ante, and the `rules` column adds the edge per total wagered (2.01% for paytable A).

## Rules assumed for each figure

**Blackjack.** A row name such as `6D S17 DAS 3:2` gives the number of decks, whether the dealer stands (S17) or hits (H17) on soft 17, double after split and the blackjack payout. Every row also assumes the dealer peeks for blackjack, doubles on any two cards unless marked `D10-11`, splits up to four hands, split aces get one card and cannot be resplit, and late surrender only where marked `LS`. The player makes the best decision for each two-card hand against each upcard, off the top of a full shoe.

| Rules | House edge |
|---|---|
| 1 deck, S17, DAS, 3 to 2 | -0.18% |
| 1 deck, H17, DAS, 3 to 2 | 0.01% |
| 1 deck, H17, DAS, 6 to 5 | 1.40% |
| 2 decks, S17, DAS | 0.18% |
| 2 decks, H17, DAS | 0.38% |
| 6 decks, S17, DAS | 0.40% |
| 6 decks, S17, no DAS | 0.54% |
| 6 decks, H17, DAS | 0.62% |
| 6 decks, H17, no DAS | 0.76% |
| 6 decks, S17, DAS, late surrender | 0.33% |
| 6 decks, H17, DAS, late surrender | 0.53% |
| 6 decks, S17, DAS, double on 10 and 11 only | 0.59% |
| 6 decks, S17, DAS, 6 to 5 | 1.76% |
| 6 decks, H17, DAS, 6 to 5 | 1.97% |
| 8 decks, S17, DAS | 0.43% |
| 8 decks, H17, DAS | 0.64% |

**Roulette.** Payouts are the standard ones in the Nevada rules for single-zero roulette and in 58 Pa. Code 617a.4, which adds the first-five bet on 0-00-1-2-3 at 6 to 1. Zero loses every outside bet. The French rows price two zero rules for even-money bets that US regulations do not cover. With la partage a zero costs half the stake, and with en prison the bet is held for one spin and returned if it then wins.

**Craps.** Payouts follow the Maryland standard craps rules. Don't pass and don't come push on 12, the field pays 2 to 1 on both 2 and 12, buy and lay commissions are 5% either up front or only on a win, and both cases are listed. Two common layout variants that are not in the Maryland paytable, a field paying 3 to 1 on 12 and Big 6 and 8 at even money, are included with an empty `payout_source`. The Fire Bet and Bonus Craps rows use both Maryland paytables. If you are new to the game, the [guide to how to play craps](https://roadplaslicer.github.io/slot-rtp-data/how-to-play-craps/?utm_source=github&utm_medium=readme&utm_campaign=Roadplaslicer) walks through the table and a full round before the numbers.

**Baccarat.** Punto banco dealt from 8 decks (and 6 decks for the main bets), with the third-card rule of 58 Pa. Code 629a.10. Banker pays 1 to 1 less 5% commission, ties push the Banker and Player bets, and a tie pays 8 to 1, the minimum the code allows, with 9 to 1 listed too. EZ Baccarat, Dragon 7, Panda 8 and the three Dragon Bonus paytables follow 629a.7 and 629a.12. The commission-free Banker bet that pays 1 to 2 on a winning 6 is a common house rule and is marked as assumed. You can deal hands and see the drawing rule in action in the free [baccarat game with the third-card table](https://roadplaslicer.github.io/slot-rtp-data/baccarat-game/?utm_source=github&utm_medium=readme&utm_campaign=Roadplaslicer).

**Sic bo.** Both paytables of 58 Pa. Code 625a.6. Small and big lose on any triple. The two paytables differ a lot. Total 5 costs 47.22% under paytable A and 11.11% under B, so the posted table matters more than the bet you pick.

**Three Card Poker.** One deck, the hand ranks of 58 Pa. Code 649a.6 (a straight beats a flush, A-2-3 is the lowest straight) and the settlement rules of 649a.11. The dealer qualifies with queen high. If the dealer does not qualify the ante wins and the play bet pushes. The ante bonus is paid on a straight or better whenever the player plays. The code chooses play or fold for every one of the 22,100 hands, and the cutoff it finds is Q-6-4.

### Where each payout comes from

| Game | Rules used |
|---|---|
| Roulette | [Nevada Gaming Control Board, Live Roulette Rules of Play](https://www.gaming.nv.gov/uploadedFiles/gamingnvgov/content/divisions/enforcement/Rules-of-Play/Live%20Roulette%20Rules%20of%20Play.pdf); [58 Pa. Code 617a.4](https://www.pacodeandbulletin.gov/Display/pacode?file=/secure/pacode/data/058/chapter617a/s617a.4.html) |
| Craps | [Maryland Lottery and Gaming, Craps Standard Rules v1.5](https://mdgaming.com/wp-content/uploads/2024/06/Craps-Standard-Rules-Version-1.5.pdf), chapters 3 and 5 |
| Baccarat | 58 Pa. Code 629a.7, 629a.10, [629a.12](https://www.pacodeandbulletin.gov/Display/pacode?file=/secure/pacode/data/058/chapter629a/s629a.12.html) |
| Sic bo | 58 Pa. Code 625a.3, [625a.6](https://www.pacodeandbulletin.gov/Display/pacode?file=/secure/pacode/data/058/chapter625a/s625a.6.html) |
| Three Card Poker | 58 Pa. Code 649a.6, 649a.11, [649a.12](https://www.pacodeandbulletin.gov/Display/pacode?file=/secure/pacode/data/058/chapter649a/s649a.12.html) |
| Blackjack | rule sets as listed; engine from [blackjack-calculator](https://github.com/Roadplaslicer/blackjack-calculator) |

The full URL of each section is in the `payout_source` column of every row.

## How values were computed

Everything except blackjack is an exact count, kept as a Python `Fraction` until it is written to the file.

| Game | Method | Size |
|---|---|---|
| Roulette | average payout over every pocket | 37 or 38 pockets |
| Craps, one-roll bets | every ordered pair of dice | 36 outcomes |
| Craps, line, place, buy, lay, hardways | number before seven, `ways / (ways + 6)` | exact fractions |
| Craps, Bonus Craps | probability of rolling every total in a set before a 7, by recursion over subsets | up to 1,024 subsets |
| Craps, Fire Bet | Markov chain over the set of points already made | 64 states |
| Baccarat | every ordered sequence of the first six cards, weighted by the cards left | 4,998,398,275,503,360 sequences for 8 decks |
| Sic bo | every roll of three dice | 216 outcomes |
| Three Card Poker | every player hand against every dealer hand that shares no card with it, counted with inclusion-exclusion over sorted hand values | 22,100 x 18,424 |
| Blackjack | recursive expected value over the remaining shoe for every two-card hand and upcard | 550 starting hands per rule set |

The pass line is a good example of how short the exact route is:

```python
from fractions import Fraction as F
ways = {t: 6 - abs(t - 7) for t in range(2, 13)}
p = {t: F(w, 36) for t, w in ways.items()}
win = p[7] + p[11] + sum(p[n] * F(ways[n], ways[n] + 6) for n in (4, 5, 6, 8, 9, 10))
print(1 - 2 * win)   # 7/495, a house edge of 1.4141%
```

The blackjack rows come from `scripts/blackjack_edges.mjs`, which runs the engine of the open-source blackjack calculator (copied unchanged to `vendor/blackjack.js`, MIT) over all 550 combinations of two cards and an upcard, weighted by their chance from a full shoe. For six decks with S17 and DAS it returns 0.4026%. Insurance is a plain fraction. With an ace showing, 16 of the other 51 cards in one deck are tens, so a bet paying 2 to 1 loses 3/51 or 5.88%, and 23/311 or 7.40% with six decks.

The tests rebuild the whole file and compare it with what is on disk, then check known fractions such as 7/495 for the pass line, 1/37 for every single-zero roulette bet, 128/5525 for Pair Plus paytable D, and the exact baccarat counts of 2,292,252,566,437,888 Banker wins, 2,230,518,282,592,256 Player wins and 475,627,426,473,216 ties out of the 8-deck total.

## Charts

`scripts/chart.py` draws a bar chart of 19 typical bets from the JSON file.

![House edge of selected casino bets, from blackjack at 0.40% to any seven at 16.67%](assets/house-edge-chart.svg)

The spread between games is smaller than the spread inside a game. A baccarat player moving from Banker to Tie pays more than 13 times as much per bet, and a craps player moving from the pass line to any seven pays almost 12 times as much.

## Contributing

New rows belong in the module for their game under `house_edge/`. A pull request should add the paytable with a link to the regulation or rule book that sets it, a test that pins at least one value to an exact fraction or an independent figure, and a rebuilt `data/` folder (`python3 scripts/build.py`). Rows for a house rule that no regulator publishes are welcome when the rule is spelled out in the `rules` column and `payout_source` is left empty.

Ultimate Texas Hold'em, Let It Ride, Pai Gow Poker and video poker paytables would fit next. Each needs a strategy search, not only a count, so they are larger pieces of work.

## License

Code is under the MIT license in `LICENSE`. The dataset in `data/` is under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); credit this repository. The paytables are taken from published state regulations and are cited row by row.

## FAQ

**Which casino game has the lowest house edge?**
Blackjack played with correct strategy at a table that pays 3 to 2 for a blackjack, around 0.40% with six decks and S17 and lower with fewer decks. Among bets that need no decisions, craps don't pass (1.36%) and pass (1.41%), with free odds behind them, and baccarat Banker (1.06%) are the cheapest.

**What is the house edge on roulette?**
2.70% (1/37) on every bet of a single-zero wheel and 5.26% (1/19) on a double-zero wheel, except the five-number bet on 0, 00, 1, 2 and 3, which costs 7.89%. La partage halves the edge on even-money bets to 1.35%.

**Is the Banker bet in baccarat really better than Player?**
Yes. With 8 decks Banker wins 45.86% of hands and Player 44.62%. After the 5% commission Banker costs 1.06% per bet and Player 1.24%. On tables that pay half on a winning Banker 6 instead of charging commission, Banker rises to 1.46% and Player becomes the cheaper bet.

**How is house edge calculated?**
Multiply each outcome's probability by what the bet wins or loses, add the results and change the sign. For a $1 bet on red on a single-zero wheel that is 18/37 x 1 - 19/37 x 1 = -1/37, a house edge of 2.70%.

**Why do sources show different numbers for the same bet?**
Usually the rules differ (decks, soft 17, paytable) or the basis does, for example per bet made or per bet resolved, per ante or per total wagered. Every row here names its rules and its basis so two figures can be compared like for like.
