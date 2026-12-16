"""Baccarat (punto banco): exact count of every ordered sequence of the first
six cards in a full shoe, with the third-card rule of 58 Pa. Code 629a.10.
Wagers and payouts from 629a.7 and 629a.12."""
from fractions import Fraction as F
from functools import lru_cache
from math import perm
from .common import Row


def banker_draws(b, p3):
    """Third-card rule for Banker. p3 is None when Player stood."""
    if b <= 2:
        return True
    if b == 7:
        return False
    if p3 is None:
        return b <= 5
    return {3: p3 != 8, 4: 2 <= p3 <= 7, 5: 4 <= p3 <= 7, 6: p3 in (6, 7)}[b]


@lru_cache(maxsize=None)
def outcome_counts(decks):
    """Counts of ordered 6-card sequences by outcome key:
    (player total, banker total, player cards, banker cards, natural flags)."""
    shoe = [16 * decks] + [4 * decks] * 9  # index = point value (0 for 10/J/Q/K)
    n = sum(shoe)
    counts = {}

    def take(v):
        c = shoe[v]
        shoe[v] -= 1
        return c

    for p1 in range(10):
        w1 = take(p1)
        for b1 in range(10):
            w2 = w1 * take(b1)
            for p2 in range(10):
                w3 = w2 * take(p2)
                for b2 in range(10):
                    w4 = w3 * take(b2)
                    if w4:
                        _finish(p1, b1, p2, b2, w4, shoe, n, counts)
                    shoe[b2] += 1
                shoe[p2] += 1
            shoe[b1] += 1
        shoe[p1] += 1
    return counts


def _finish(p1, b1, p2, b2, w, shoe, n, counts):
    p, b = (p1 + p2) % 10, (b1 + b2) % 10

    def add(pt, bt, pc, bc, weight, used):
        # unused cards among the six are free: multiply by their orderings
        weight *= perm(n - used, 6 - used)
        nat = p >= 8 or b >= 8
        key = (pt, bt, pc, bc, (p >= 8 and pc == 2), (b >= 8 and bc == 2), nat)
        counts[key] = counts.get(key, 0) + weight

    if p >= 8 or b >= 8:
        add(p, b, 2, 2, w, 4)
        return
    if p <= 5:
        for p3 in range(10):
            c = shoe[p3]
            if not c:
                continue
            shoe[p3] -= 1
            pt = (p + p3) % 10
            if banker_draws(b, p3):
                for b3 in range(10):
                    c2 = shoe[b3]
                    if c2:
                        add(pt, (b + b3) % 10, 3, 3, w * c * c2, 6)
            else:
                add(pt, b, 3, 2, w * c, 5)
            shoe[p3] += 1
    elif banker_draws(b, None):
        for b3 in range(10):
            c2 = shoe[b3]
            if c2:
                add(p, (b + b3) % 10, 2, 3, w * c2, 5)
    else:
        add(p, b, 2, 2, w, 4)


def probabilities(decks):
    counts = outcome_counts(decks)
    total = sum(counts.values())
    return {k: F(v, total) for k, v in counts.items()}, total


def rows(deck_list=(8, 6)):
    out = []
    for decks in deck_list:
        pr, total = probabilities(decks)
        var = f"{decks} decks"
        P = lambda cond: sum(v for k, v in pr.items() if cond(*k))
        bw = P(lambda pt, bt, pc, bc, pn, bn, nat: bt > pt)
        pw = P(lambda pt, bt, pc, bc, pn, bn, nat: pt > bt)
        tie = 1 - bw - pw
        rules = "punto banco, third-card rule of 58 Pa. Code 629a.10; ties push Banker and Player"
        m = f"exact count of all {total:,} ordered six-card sequences"
        out.append(Row("Baccarat", var, "Banker", "1 to 1 less 5% commission",
                       -(bw * F(95, 100) - pw), "per bet (ties counted as bets)", rules, m, "pa_baccarat_pay", bw))
        out.append(Row("Baccarat", var, "Player", "1 to 1", -(pw - bw),
                       "per bet (ties counted as bets)", rules, m, "pa_baccarat_pay", pw))
        out.append(Row("Baccarat", var, "Tie", "8 to 1", -(tie * 8 - (1 - tie)), "per bet", rules, m,
                       "pa_baccarat_pay", tie))
        out.append(Row("Baccarat", var, "Tie", "9 to 1", -(tie * 9 - (1 - tie)), "per bet",
                       rules + "; 629a.12(b) sets 8 to 1 as the minimum", m, "pa_baccarat_pay", tie))
        if decks != 8:
            continue
        # Commission-free Banker paying 1 to 2 on a winning 6 (often sold as Super 6).
        b6 = P(lambda pt, bt, pc, bc, pn, bn, nat: bt > pt and bt == 6)
        out.append(Row("Baccarat", var + ", no commission", "Banker, win on 6 pays 1 to 2", "1 to 1, 1 to 2 on a 6",
                       -((bw - b6) + b6 / 2 - pw), "per bet (ties counted as bets)",
                       "assumed house rule, not in the Pennsylvania paytable", m, "", bw))
        # EZ Baccarat (629a.7, 629a.12): no commission, Banker pushes on a Dragon 7.
        d7 = P(lambda pt, bt, pc, bc, pn, bn, nat: bc == 3 and bt == 7 and pt < 7)
        p8 = P(lambda pt, bt, pc, bc, pn, bn, nat: pc == 3 and pt == 8 and bt < 8)
        ez = "EZ Baccarat, 8 decks"
        out.append(Row("Baccarat", ez, "Banker", "1 to 1, push on Dragon 7", -((bw - d7) - pw),
                       "per bet (ties counted as bets)", "no commission; Banker three-card 7 over Player is a push",
                       m, "pa_baccarat_wagers", bw - d7))
        out.append(Row("Baccarat", ez, "Dragon 7", "40 to 1", -(d7 * 40 - (1 - d7)), "per bet",
                       "Banker wins with a three-card 7", m, "pa_baccarat_pay", d7))
        out.append(Row("Baccarat", ez, "Panda 8", "25 to 1", -(p8 * 25 - (1 - p8)), "per bet",
                       "Player wins with a three-card 8", m, "pa_baccarat_pay", p8))
        # Dragon Bonus, paytables A-C of 629a.12(e)
        tables = {"A": {9: 30, 8: 10, 7: 6, 6: 4, 5: 2, 4: 1},
                  "B": {9: 20, 8: 8, 7: 7, 6: 4, 5: 3, 4: 1},
                  "C": {9: 30, 8: 10, 7: 4, 6: 4, 5: 2, 4: 2}}
        for side in ("Player", "Banker"):
            for name, tab in tables.items():
                ev = F(0)
                win = F(0)
                for (pt, bt, pc, bc, pn, bn, nat), v in pr.items():
                    mine, other = (pt, bt) if side == "Player" else (bt, pt)
                    my_nat, other_nat = (pn, bn) if side == "Player" else (bn, pn)
                    if my_nat:
                        if other_nat and mine == other:
                            r = 0
                        elif mine > other:
                            r = 1
                        else:
                            r = -1
                    elif other_nat:
                        r = -1
                    else:
                        r = tab.get(mine - other, -1) if mine - other >= 4 else -1
                    ev += v * r
                    win += v if r > 0 else 0
                out.append(Row("Baccarat", var, f"Dragon Bonus on {side}, paytable {name}",
                               "/".join(str(tab[m]) for m in (9, 8, 7, 6, 5, 4))
                               + " to 1 for a win by 9/8/7/6/5/4; natural win 1 to 1",
                               -ev, "per bet", "629a.7(a)(4): non-natural wins by 4+ points pay by margin; natural tie pushes",
                               m, "pa_baccarat_pay", win))
    return out
