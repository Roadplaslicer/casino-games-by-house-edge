"""Roulette: every bet on single-zero and double-zero wheels, priced by
walking each pocket once. Payouts from the NGCB and 58 Pa. Code 617a.4."""
from fractions import Fraction as F
from .common import Row

RED = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
ZERO, DOUBLE_ZERO = 0, 37  # 37 stands for "00"

BETS = [  # (bet, covered numbers, payout to 1)
    ("Straight up", {17}, 35),
    ("Split", {17, 20}, 17),
    ("Street", {16, 17, 18}, 11),
    ("Corner", {16, 17, 19, 20}, 8),
    ("Six line", {16, 17, 18, 19, 20, 21}, 5),
    ("Dozen", set(range(1, 13)), 2),
    ("Column", set(range(1, 37, 3)), 2),
    ("Red or black", RED, 1),
    ("Odd or even", set(range(1, 37, 2)), 1),
    ("Low or high (1-18 / 19-36)", set(range(1, 19)), 1),
]


def edge(numbers, pays, pockets):
    """Exact house edge of a 1-unit bet: average over all pockets."""
    back = sum(pays + 1 for p in pockets if p in numbers)
    return 1 - F(back, len(pockets)), F(len(numbers & set(pockets)), len(pockets))


def rows():
    single = list(range(0, 37))
    double = single + [DOUBLE_ZERO]
    out = []
    for name, nums, pays in BETS:
        e, wp = edge(nums, pays, single)
        out.append(Row("Roulette", "European, single zero (37 pockets)", name, f"{pays} to 1", e,
                       "per bet", "0 loses all outside bets", "exact enumeration of 37 pockets",
                       "nv_roulette", wp))
    for name, nums, pays in BETS:
        e, wp = edge(nums, pays, double)
        out.append(Row("Roulette", "American, double zero (38 pockets)", name, f"{pays} to 1", e,
                       "per bet", "0 and 00 lose all outside bets", "exact enumeration of 38 pockets",
                       "pa_roulette", wp))
    e, wp = edge({ZERO, DOUBLE_ZERO, 1, 2, 3}, 6, double)
    out.append(Row("Roulette", "American, double zero (38 pockets)", "First five (0, 00, 1, 2, 3)",
                   "6 to 1", e, "per bet", "", "exact enumeration of 38 pockets", "pa_roulette", wp))
    e, wp = edge({ZERO, 1, 2}, 11, double)
    out.append(Row("Roulette", "American, double zero (38 pockets)", "Three numbers with zero (0-1-2, 0-00-2, 00-2-3)",
                   "11 to 1", e, "per bet", "", "exact enumeration of 38 pockets", "pa_roulette", wp))

    # Even-money bets with a zero rule (French tables). Payouts are standard 1 to 1;
    # the zero rule is stated in the rules column and priced here.
    p_win, p_zero = F(18, 37), F(1, 37)
    la_partage = -(p_win - (1 - p_win - p_zero) - p_zero * F(1, 2))
    out.append(Row("Roulette", "French, single zero", "Even-money bet with la partage", "1 to 1",
                   la_partage, "per bet", "on 0 the even-money bet loses half the stake",
                   "exact, 37 pockets", "", p_win))
    # En prison: on 0 the bet is held for one spin; a win then returns the stake,
    # a loss or a second 0 loses it.
    en_prison = -(p_win - (1 - p_win - p_zero) - p_zero * (1 - p_win))
    out.append(Row("Roulette", "French, single zero", "Even-money bet with en prison", "1 to 1",
                   en_prison, "per bet",
                   "on 0 the bet is imprisoned for one spin: a win returns the stake, anything else loses it",
                   "exact, 37 pockets", "", p_win))
    return out
