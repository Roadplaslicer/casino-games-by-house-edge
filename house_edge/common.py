"""Shared helpers: one Row per bet, sources, payout parsing."""
from dataclasses import dataclass, field
from fractions import Fraction

PA = "https://www.pacodeandbulletin.gov/Display/pacode?file=/secure/pacode/data/058/chapter{ch}/s{sec}.html"

SOURCES = {
    "nv_roulette": "https://www.gaming.nv.gov/uploadedFiles/gamingnvgov/content/divisions/enforcement/Rules-of-Play/Live%20Roulette%20Rules%20of%20Play.pdf",
    "pa_roulette": PA.format(ch="617a", sec="617a.4"),
    "md_craps": "https://mdgaming.com/wp-content/uploads/2024/06/Craps-Standard-Rules-Version-1.5.pdf",
    "pa_sicbo": PA.format(ch="625a", sec="625a.6"),
    "pa_sicbo_wagers": PA.format(ch="625a", sec="625a.3"),
    "pa_baccarat_wagers": PA.format(ch="629a", sec="629a.7"),
    "pa_baccarat_draw": PA.format(ch="629a", sec="629a.10"),
    "pa_baccarat_pay": PA.format(ch="629a", sec="629a.12"),
    "pa_3cp_rank": PA.format(ch="649a", sec="649a.6"),
    "pa_3cp_round": PA.format(ch="649a", sec="649a.11"),
    "pa_3cp_pay": PA.format(ch="649a", sec="649a.12"),
    "bj_engine": "https://github.com/Roadplaslicer/blackjack-calculator",
}

FIELDS = [
    "id", "game", "variant", "bet", "payout", "house_edge", "house_edge_pct",
    "exact", "win_probability", "edge_basis", "rules", "method", "payout_source",
]


@dataclass
class Row:
    game: str
    variant: str
    bet: str
    payout: str
    edge: object            # Fraction (exact) or float
    basis: str
    rules: str
    method: str
    source: str             # key of SOURCES, or "" for an assumed variant
    win_probability: object = None
    id: str = field(default="")

    def as_dict(self):
        exact = isinstance(self.edge, Fraction)
        e = float(self.edge)
        wp = self.win_probability
        return {
            "id": self.id,
            "game": self.game,
            "variant": self.variant,
            "bet": self.bet,
            "payout": self.payout,
            "house_edge": round(e, 8),
            "house_edge_pct": round(100 * e, 4),
            "exact": f"{self.edge.numerator}/{self.edge.denominator}" if exact else "",
            "win_probability": "" if wp is None else round(float(wp), 8),
            "edge_basis": self.basis,
            "rules": self.rules,
            "method": self.method,
            "payout_source": SOURCES.get(self.source, self.source),
        }

