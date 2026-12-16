"""Sic bo: every wager in 58 Pa. Code 625a.3, priced over all 216 rolls of
three dice for both paytables in 625a.6."""
from fractions import Fraction as F
from itertools import product
from .common import Row

ROLLS = list(product(range(1, 7), repeat=3))  # 216 equally likely ordered rolls

PAYTABLES = {
    "A": {"triple": 150, "double": 8, "any_triple": 24, "combo": 5, "single3": 3,
          "total": {4: 50, 5: 18, 6: 14, 7: 12, 8: 8, 9: 6, 10: 6, 11: 6, 12: 6,
                    13: 8, 14: 12, 15: 14, 16: 18, 17: 50}},
    "B": {"triple": 180, "double": 11, "any_triple": 31, "combo": 6, "single3": 12,
          "total": {4: 62, 5: 31, 6: 18, 7: 12, 8: 8, 9: 7, 10: 6, 11: 6, 12: 7,
                    13: 8, 14: 12, 15: 18, 16: 31, 17: 62}},
}


def price(result):
    """result(roll) -> net win per unit. Returns (edge, win probability)."""
    nets = [result(r) for r in ROLLS]
    return -F(sum(nets), 216), F(sum(1 for n in nets if n > 0), 216)


def rows():
    out = []
    for name, pt in PAYTABLES.items():
        def add(bet, payout, fn, rules=""):
            e, wp = price(fn)
            out.append(Row("Sic bo", f"Paytable {name}", bet, payout, e, "per bet", rules,
                           "exact enumeration of 216 rolls", "pa_sicbo", wp))

        is_triple = lambda r: r[0] == r[1] == r[2]
        add("Small (4-10)", "1 to 1",
            lambda r: 1 if 4 <= sum(r) <= 10 and not is_triple(r) else -1, "loses on any triple")
        add("Big (11-17)", "1 to 1",
            lambda r: 1 if 11 <= sum(r) <= 17 and not is_triple(r) else -1, "loses on any triple")
        for t, pay in pt["total"].items():
            add(f"Total {t}", f"{pay} to 1", lambda r, t=t, pay=pay: pay if sum(r) == t else -1)
        add("Specific triple (e.g. three 4s)", f"{pt['triple']} to 1",
            lambda r: pt["triple"] if r == (4, 4, 4) else -1)
        add("Any triple", f"{pt['any_triple']} to 1",
            lambda r: pt["any_triple"] if is_triple(r) else -1)
        add("Specific double (e.g. two 4s)", f"{pt['double']} to 1",
            lambda r: pt["double"] if r.count(4) >= 2 else -1)
        add("Two-dice combination (e.g. 1 and 2)", f"{pt['combo']} to 1",
            lambda r: pt["combo"] if 1 in r and 2 in r else -1)
        single = {1: 1, 2: 2, 3: pt["single3"]}
        add("Single number (one of a kind)", f"1 / 2 / {pt['single3']} to 1 for one / two / three dice",
            lambda r: single.get(r.count(4), -1))
    return out
