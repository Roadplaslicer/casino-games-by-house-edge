"""Craps: line bets, odds, place/buy/lay, field, hardways, one-roll bets,
Fire Bet and Bonus Craps, all as exact fractions from the 36 dice outcomes.
Payouts from the Maryland standard craps rules (MLGCA v1.5)."""
from fractions import Fraction as F
from functools import lru_cache
from .common import Row

WAYS = {t: 6 - abs(t - 7) for t in range(2, 13)}
P = {t: F(w, 36) for t, w in WAYS.items()}
POINTS = (4, 5, 6, 8, 9, 10)
MD = "md_craps"


def before_seven(n):
    return F(WAYS[n], WAYS[n] + 6)


def line_bets():
    win = P[7] + P[11] + sum(P[n] * before_seven(n) for n in POINTS)
    lose = 1 - win
    passline = lose - win
    # Don't pass: 12 on come-out is a push (MD 3A(2)(c)).
    dp_win = P[2] + P[3] + sum(P[n] * (1 - before_seven(n)) for n in POINTS)
    dp_lose = P[7] + P[11] + sum(P[n] * before_seven(n) for n in POINTS)
    dontpass = dp_lose - dp_win
    return [
        Row("Craps", "Standard", "Pass line / come", "1 to 1", passline, "per bet made",
            "", "exact, 36 outcomes", MD, win),
        Row("Craps", "Standard", "Don't pass / don't come (bar 12)", "1 to 1", dontpass,
            "per bet made (12 push counted as a bet)", "12 on the come-out is a push",
            "exact, 36 outcomes", MD, dp_win),
        Row("Craps", "Standard", "Don't pass / don't come (bar 12)", "1 to 1",
            dontpass / (1 - P[12]), "per bet resolved (pushes excluded)",
            "12 on the come-out is a push", "exact, 36 outcomes", MD),
    ], win


def odds_rows():
    out = []
    for n, pay in ((4, F(2)), (5, F(3, 2)), (6, F(6, 5))):
        q = before_seven(n)
        e = -(q * pay - (1 - q))
        out.append(Row("Craps", "Standard", f"Free odds behind pass/come on {n} or {14 - n}",
                       f"{pay.numerator} to {pay.denominator}", e, "per bet", "", "exact", MD, q))
        e = -((1 - q) / pay - q)
        out.append(Row("Craps", "Standard", f"Lay odds behind don't pass/don't come on {n} or {14 - n}",
                       f"{pay.denominator} to {pay.numerator}", e, "per bet", "", "exact", MD, 1 - q))
    return out


def combined_with_odds(pass_win, mult):
    """Pass line plus odds: house edge per total amount wagered.
    mult maps each point to its odds multiple."""
    pays = {4: F(2), 10: F(2), 5: F(3, 2), 9: F(3, 2), 6: F(6, 5), 8: F(6, 5)}
    loss = 1 - 2 * pass_win  # expected loss on the line bet (odds have zero edge)
    staked = 1 + sum(P[n] * mult[n] for n in POINTS)
    return loss / staked


def place_buy_lay():
    out = []
    place = {4: F(9, 5), 5: F(7, 5), 6: F(7, 6)}
    place_lose = {4: F(5, 11), 5: F(5, 8), 6: F(4, 5)}
    true = {4: F(2), 5: F(3, 2), 6: F(6, 5)}
    vig = F(5, 100)
    for n in (4, 5, 6):
        q = before_seven(n)
        label = f"{n} or {14 - n}"
        e = -(q * place[n] - (1 - q))
        out.append(Row("Craps", "Standard", f"Place to win {label}", f"{place[n].numerator} to {place[n].denominator}",
                       e, "per bet resolved", "", "exact", MD, q))
        e = -((1 - q) * place_lose[n] - q)
        out.append(Row("Craps", "Standard", f"Place to lose {label}",
                       f"{place_lose[n].numerator} to {place_lose[n].denominator}",
                       e, "per bet resolved", "", "exact", MD, 1 - q))
        # Buy: true odds, 5% of the bet as commission.
        e = -(q * (true[n] - vig) - (1 - q))
        out.append(Row("Craps", "Standard", f"Buy {label}, 5% commission on wins only",
                       f"{true[n].numerator} to {true[n].denominator} less 5% of the bet",
                       e, "per bet resolved", "commission 5% of the bet, taken only from a win",
                       "exact", MD, q))
        e = -(q * true[n] - (1 - q) - vig) / (1 + vig)
        out.append(Row("Craps", "Standard", f"Buy {label}, 5% commission paid up front",
                       f"{true[n].numerator} to {true[n].denominator}",
                       e, "per total paid (bet + commission)", "commission 5% of the bet, paid when the bet is made",
                       "exact", MD, q))
        # Lay: true odds against, commission 5% of the potential win.
        win_amt = 1 / true[n]
        e = -((1 - q) * win_amt * (1 - vig) - q)
        out.append(Row("Craps", "Standard", f"Lay {label}, 5% of the win taken from a win",
                       f"{true[n].denominator} to {true[n].numerator} less 5% of the win",
                       e, "per amount laid", "commission 5% of the win, taken only from a win",
                       "exact", MD, 1 - q))
        e = -((1 - q) * win_amt - q - vig * win_amt) / (1 + vig * win_amt)
        out.append(Row("Craps", "Standard", f"Lay {label}, 5% of the win paid up front",
                       f"{true[n].denominator} to {true[n].numerator}",
                       e, "per total paid (lay + commission)", "commission 5% of the win, paid when the bet is made",
                       "exact", MD, 1 - q))
    return out


def one_roll(name, pay_by_combo, source=MD, rules="", basis="per bet"):
    """pay_by_combo(d1, d2) -> net result per unit (e.g. 30 or -1)."""
    ev = sum(F(pay_by_combo(a, b), 36) for a in range(1, 7) for b in range(1, 7))
    wins = sum(1 for a in range(1, 7) for b in range(1, 7) if pay_by_combo(a, b) > 0)
    return Row("Craps", "Standard", name, "", -ev, basis, rules, "exact, 36 outcomes", source, F(wins, 36))


def prop_bets():
    rows = []

    def r(name, payout, f, **kw):
        row = one_roll(name, f, **kw)
        row.payout = payout
        rows.append(row)

    field = {2: 2, 3: 1, 4: 1, 9: 1, 10: 1, 11: 1, 12: 2}
    r("Field (2 and 12 pay 2 to 1)", "1 to 1, 2 to 1 on 2 and 12", lambda a, b: field.get(a + b, -1))
    field3 = {**field, 12: 3}
    r("Field (12 pays 3 to 1)", "1 to 1, 2 to 1 on 2, 3 to 1 on 12", lambda a, b: field3.get(a + b, -1),
      source="", rules="common variant, not in the Maryland paytable")
    r("Any seven", "4 to 1", lambda a, b: 4 if a + b == 7 else -1)
    r("Any craps (2, 3, 12)", "7 to 1", lambda a, b: 7 if a + b in (2, 3, 12) else -1)
    r("Craps 2", "30 to 1", lambda a, b: 30 if a + b == 2 else -1)
    r("Craps 12", "30 to 1", lambda a, b: 30 if a + b == 12 else -1)
    r("Craps 3", "15 to 1", lambda a, b: 15 if a + b == 3 else -1)
    r("Yo (11 in one roll)", "15 to 1", lambda a, b: 15 if a + b == 11 else -1)
    r("Hard way on the hop (2-2, 3-3, 4-4, 5-5)", "30 to 1", lambda a, b: 30 if (a, b) == (3, 3) else -1)
    r("Easy hop (one two-dice combination, e.g. 1-4)", "15 to 1",
      lambda a, b: 15 if {a, b} == {1, 4} else -1)
    r("6-7-8", "1 to 1, 2 to 1 on 3-3 and 4-4",
      lambda a, b: (2 if a == b else 1) if a + b in (6, 7, 8) else -1)

    def c_and_e(a, b):  # half on any craps at 7 to 1, half on 11 at 15 to 1
        t = a + b
        return F(1, 2) * (7 if t in (2, 3, 12) else -1) + F(1, 2) * (15 if t == 11 else -1)
    r("C and E (craps-eleven)", "any craps 7 to 1, 11 at 15 to 1, half the bet each", c_and_e)

    def horn(a, b, extra=None):
        t = a + b
        pay = {2: 30, 3: 15, 11: 15, 12: 30}
        units = {2: 1, 3: 1, 11: 1, 12: 1}
        if extra:
            units[extra] += 1
        total = sum(units.values())
        return F(sum(u * (pay[k] if k == t else -1) for k, u in units.items()), total)
    r("Horn (2, 3, 11, 12 in four parts)", "30 to 1 on 2 and 12, 15 to 1 on 3 and 11", horn)
    r("Horn high 12 (or 2)", "five parts, two on 12", lambda a, b: horn(a, b, 12))
    r("Horn high 11 (or 3)", "five parts, two on 11", lambda a, b: horn(a, b, 11))

    def whirl(a, b):
        t = a + b
        pay = {2: 30, 3: 15, 11: 15, 12: 30, 7: 4}
        return F(sum((pay[k] if k == t else -1) for k in pay), 5)
    r("Whirl / world (horn plus any seven, five parts)", "five parts, one on any seven", whirl)
    return rows


def hardways():
    out = []
    for n, pay in ((4, 7), (10, 7), (6, 9), (8, 9)):
        # hard n: 1 way; easy n: WAYS[n]-1; seven: 6
        q = F(1, 1 + (WAYS[n] - 1) + 6)
        e = -(q * pay - (1 - q))
        out.append(Row("Craps", "Standard", f"Hard {n}", f"{pay} to 1", e, "per bet resolved",
                       "", "exact", MD, q))
    big = before_seven(6)
    out.append(Row("Craps", "Standard", "Big 6 or Big 8 at even money", "1 to 1", -(big - (1 - big)),
                   "per bet resolved", "common layout box, not in the Maryland paytable", "exact", "", big))
    return out


@lru_cache(maxsize=None)
def _collect_all(remaining):
    """P(all totals in `remaining` are rolled before a 7)."""
    if not remaining:
        return F(1)
    denom = P[7] + sum(P[t] for t in remaining)
    return sum(P[t] / denom * _collect_all(remaining - {t}) for t in remaining)


def bonus_craps():
    small, tall = frozenset({2, 3, 4, 5, 6}), frozenset({8, 9, 10, 11, 12})
    out = []
    for table, pays in (("A", (34, 175, 34)), ("B", (30, 150, 30))):
        for (name, s), pay in zip((("All Small", small), ("All or Nothing at All", small | tall), ("All Tall", tall)), pays):
            q = _collect_all(s)
            out.append(Row("Craps", f"Bonus Craps, paytable {table}", name, f"{pay} to 1",
                           -(q * pay - (1 - q)), "per bet", "every listed total before a 7, starting on the come-out",
                           "exact recursion over sets of totals", MD, q))
    return out


def fire_bet_distribution():
    """Distribution of the number of different points a shooter makes before sevening out."""
    pt = {n: P[n] / sum(P[m] for m in POINTS) for n in POINTS}  # point given that one is set
    made = {n: before_seven(n) for n in POINTS}
    end = sum(pt[n] * (1 - made[n]) for n in POINTS)

    @lru_cache(maxsize=None)
    def dist(done):
        stay = sum(pt[n] * made[n] for n in done)
        res = {len(done): end}
        for n in POINTS:
            if n not in done:
                for k, v in dist(done | {n}).items():
                    res[k] = res.get(k, 0) + pt[n] * made[n] * v
        return {k: v / (1 - stay) for k, v in res.items()}
    return dist(frozenset())


def fire_bet():
    d = fire_bet_distribution()
    out = []
    for table, pays in (("A", {4: 24, 5: 249, 6: 999}), ("B", {4: 39, 5: 199, 6: 499})):
        ev = sum(d.get(k, 0) * pays.get(k, -1) for k in range(7))
        out.append(Row("Craps", f"Fire Bet, paytable {table}", "Fire Bet",
                       f"{pays[4]} / {pays[5]} / {pays[6]} to 1 for 4 / 5 / 6 points",
                       -ev, "per bet", "different points made before the seven-out",
                       "exact Markov chain over points made", MD, sum(d.get(k, 0) for k in (4, 5, 6))))
    return out


def rows():
    out, pass_win = line_bets()
    out += odds_rows()
    for name, mult in (("1x", {n: 1 for n in POINTS}), ("2x", {n: 2 for n in POINTS}),
                       ("3-4-5x", {4: 3, 10: 3, 5: 4, 9: 4, 6: 5, 8: 5}),
                       ("10x", {n: 10 for n in POINTS}), ("100x", {n: 100 for n in POINTS})):
        out.append(Row("Craps", "Standard", f"Pass line with {name} odds", "1 to 1 plus true odds",
                       combined_with_odds(pass_win, mult), "per total amount wagered",
                       "full odds taken on every point", "exact", MD))
    out += place_buy_lay() + hardways() + prop_bets() + fire_bet() + bonus_craps()
    return out
