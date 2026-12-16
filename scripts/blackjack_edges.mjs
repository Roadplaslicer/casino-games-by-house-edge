// Whole-game blackjack house edge for each rule set below, computed with the
// exact composition-dependent engine of Roadplaslicer/blackjack-calculator
// (vendor/blackjack.js, MIT). Writes data/blackjack_edges.json.
// Usage: node scripts/blackjack_edges.mjs [--quick]
import { writeFileSync } from 'node:fs';
import { Calculator, fullShoe } from '../vendor/blackjack.js';

export function houseEdge(rules) {
  const calc = new Calculator(rules);
  const shoe = fullShoe(calc.rules.decks);
  const n = shoe.reduce((a, b) => a + b, 0);
  let ev = 0;
  for (let a = 1; a <= 10; a++) {
    for (let b = a; b <= 10; b++) {
      for (let u = 1; u <= 10; u++) {
        const s = shoe.slice();
        let p = s[a] / n; s[a]--;
        p *= s[b] / (n - 1); s[b]--;
        if (a !== b) p *= 2;
        p *= s[u] / (n - 2); s[u]--;
        const e = calc.evaluate([a, b], u);
        const pbj = e.pDealerBlackjack;
        if (e.blackjack) ev += p * (1 - pbj) * calc.rules.blackjackPays;
        else ev += p * (-pbj + (1 - pbj) * e.actions[e.best]);
      }
    }
  }
  return -ev;
}

const S17 = { hitSoft17: false }, H17 = { hitSoft17: true };
export const RULE_SETS = [
  { decks: 1, ...S17 }, { decks: 1, ...H17 }, { decks: 1, ...H17, blackjackPays: 1.2 },
  { decks: 2, ...S17 }, { decks: 2, ...H17 },
  { decks: 6, ...S17 }, { decks: 6, ...H17 },
  { decks: 6, ...S17, doubleAfterSplit: false }, { decks: 6, ...H17, doubleAfterSplit: false },
  { decks: 6, ...S17, lateSurrender: true }, { decks: 6, ...H17, lateSurrender: true },
  { decks: 6, ...S17, blackjackPays: 1.2 }, { decks: 6, ...H17, blackjackPays: 1.2 },
  { decks: 6, ...S17, doubleOn: '10-11' },
  { decks: 8, ...S17 }, { decks: 8, ...H17 },
];

if (import.meta.url === `file://${process.argv[1]}`) {
  const quick = process.argv.includes('--quick');
  const sets = quick ? RULE_SETS.filter((r) => r.decks === 1 && !r.hitSoft17) : RULE_SETS;
  const out = [];
  for (const r of sets) {
    const t = Date.now();
    const edge = houseEdge(r);
    const rules = new Calculator(r).rules;
    out.push({ rules, house_edge: edge });
    console.log(`${JSON.stringify(r)}  house edge ${(edge * 100).toFixed(4)}%  (${((Date.now() - t) / 1000).toFixed(1)} s)`);
  }
  if (!quick) writeFileSync(new URL('../data/blackjack_edges.json', import.meta.url), JSON.stringify(out, null, 2) + '\n');
}
