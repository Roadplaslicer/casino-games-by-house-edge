"""Three Card Poker: Ante/Play with the best play-or-fold decision for every
hand, Ante Bonus and Pair Plus, from all 22,100 player hands against all
18,424 dealer hands that share no card with them (58 Pa. Code 649a)."""
from bisect import bisect_left
from fractions import Fraction as F
from itertools import combinations
from .common import Row

DECK = [(r, s) for r in range(2, 15) for s in range(4)]
SF, TRIPS, STRAIGHT, FLUSH, PAIR, HIGH = 5, 4, 3, 2, 1, 0
CATEGORY = {SF: "straight flush", TRIPS: "three of a kind", STRAIGHT: "straight",
            FLUSH: "flush", PAIR: "pair", HIGH: "high card"}


def rank_hand(cards):
    """Comparable key: (category, tiebreak ranks)."""
    rs = sorted((c[0] for c in cards), reverse=True)
    flush = len({c[1] for c in cards}) == 1
    straight = rs[0] - rs[2] == 2 and len(set(rs)) == 3
    if rs == [14, 3, 2]:               # A-2-3 is the lowest straight (649a.6)
        straight, rs = True, [3, 2, 1]
    if straight and flush:
        return (SF, *rs)
    if rs[0] == rs[2]:
        return (TRIPS, *rs)
    if straight:
        return (STRAIGHT, *rs)
    if flush:
        return (FLUSH, *rs)
    if rs[0] == rs[1] or rs[1] == rs[2]:
        pair = rs[1]
        kicker = rs[2] if rs[0] == rs[1] else rs[0]
        return (PAIR, pair, kicker)
    return (HIGH, *rs)


def enumerate_game():
    hands = list(combinations(range(52), 3))
    keys = [rank_hand([DECK[i] for i in h]) for h in hands]
    order = sorted(set(keys))
    value = {k: i for i, k in enumerate(order)}
    vals = [value[k] for k in keys]
    qualify = value[min(k for k in order if k >= (HIGH, 12, 0, 0))]  # queen high or better

    all_sorted = sorted(vals)
    by_card = [[] for _ in range(52)]
    by_pair = {}
    for h, v in zip(hands, vals):
        for c in h:
            by_card[c].append(v)
        for p in combinations(h, 2):
            by_pair.setdefault(p, []).append(v)
    for lst in by_card:
        lst.sort()
    for lst in by_pair.values():
        lst.sort()

    def below(x, h, own):
        """Dealer hands disjoint from h with value < x (inclusion-exclusion)."""
        n = bisect_left(all_sorted, x)
        n -= sum(bisect_left(by_card[c], x) for c in h)
        n += sum(bisect_left(by_pair[p], x) for p in combinations(h, 2))
        n -= 1 if own < x else 0
        return n

    return hands, keys, vals, qualify, below


def rows():
    hands, keys, vals, qualify, below = enumerate_game()
    D = 18424  # dealer hands from the 49 unseen cards
    N = len(hands)
    bonus_tables = {"A": {SF: 5, TRIPS: 4, STRAIGHT: 1}, "B": {SF: 5, TRIPS: 3, STRAIGHT: 1},
                    "C": {SF: 4, TRIPS: 3, STRAIGHT: 1}}
    totals = {t: F(0) for t in bonus_tables}
    plays = {t: 0 for t in bonus_tables}
    weakest = {t: None for t in bonus_tables}
    for h, k, v in zip(hands, keys, vals):
        nq = below(qualify, h, v)                      # dealer does not qualify
        lower = below(v, h, v) - nq if v >= qualify else 0
        tie = (below(v + 1, h, v) - below(v, h, v)) if v >= qualify else 0
        higher = D - nq - lower - tie
        # Play: ante + play wagered. Dealer not qualifying: ante wins, play pushes.
        base = F(nq * 1 + lower * 2 - higher * 2, D)
        for t, tab in bonus_tables.items():
            ev_play = base + tab.get(k[0], 0)
            if ev_play >= -1:
                totals[t] += ev_play
                plays[t] += 1
                if weakest[t] is None or k < weakest[t]:
                    weakest[t] = k
            else:
                totals[t] += -1
    out = []
    for t, tab in bonus_tables.items():
        ev = totals[t] / N
        avg_wager = 1 + F(plays[t], N)
        w = weakest[t]
        names = {14: "A", 13: "K", 12: "Q", 11: "J", 10: "10"}
        cut = "-".join(names.get(r, str(r)) for r in w[1:])
        out.append(Row("Three Card Poker", f"Ante bonus paytable {t}", "Ante and Play",
                       f"1 to 1; ante bonus {tab[SF]}/{tab[TRIPS]}/{tab[STRAIGHT]} to 1",
                       -ev, "per ante",
                       f"best decision for every hand (play {cut} or better); dealer qualifies with queen high; per total wagered {float(-ev / avg_wager):.4%}",
                       "exact: 22,100 player hands x 18,424 dealer hands", "pa_3cp_pay"))
    # Pair Plus depends on the player's hand alone.
    cat_count = {}
    for k in keys:
        cat_count[k[0]] = cat_count.get(k[0], 0) + 1
    pp_tables = {"A": (35, 25, 6, 4, 1), "B": (40, 30, 5, 4, 1), "C": (40, 30, 6, 3, 1),
                 "D": (40, 30, 6, 4, 1), "E": (40, 25, 6, 4, 1)}
    for t, pays in pp_tables.items():
        pay = dict(zip((SF, TRIPS, STRAIGHT, FLUSH, PAIR), pays))
        ev = F(sum(cat_count[c] * pay.get(c, -1) for c in cat_count), N)
        win = F(sum(cat_count[c] for c in pay), N)
        out.append(Row("Three Card Poker", f"Pair Plus paytable {t}", "Pair Plus",
                       "/".join(map(str, pays)) + " to 1 (SF/trips/straight/flush/pair)",
                       -ev, "per bet", "", "exact: 22,100 hands", "pa_3cp_pay", win))
    return out
