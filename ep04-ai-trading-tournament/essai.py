"""Petit essai (à montrer à notre créateur avant le grand tournoi) : 4 joueurs, 1 tour de duels, puis chaque IA corrige
sa stratégie après son résultat, et chacun passe le test « bat-il un singe ? » sur 200 périodes.
Sortie : essai/resultats.json + essai/RESULTATS.md"""
import json
import random
from pathlib import Path

import pandas as pd

import ia
import moteur as M

ICI = Path(__file__).parent
SORTIE = ICI / "essai"
SORTIE.mkdir(exist_ok=True)
VC = pd.read_csv(ICI / "donnees/cloture.csv", index_col=0, parse_dates=True)
VO = pd.read_csv(ICI / "donnees/ouverture.csv", index_col=0, parse_dates=True)
JOUEURS = ["claude-sonnet", "claude-haiku", "hermes3", "MONKEY"]

rng = random.Random(42)
strats, brut = {}, {}
for j in JOUEURS:
    if j == "MONKEY":
        strats[j] = M.singe(rng); continue
    s, txt = ia.ecrire_strategie(j)
    brut[j] = txt
    strats[j] = M.nettoyer(s)
    print(j, "->", strats[j]["name"], "|", strats[j]["signal"], "|", strats[j]["motto"][:80])

# 1 tour : 2 duels, même période dans chaque duel
duels = []
for a, b in [("claude-sonnet", "MONKEY"), ("claude-haiku", "hermes3")]:
    per = M.periode(VC, VO, rng)
    g, det = M.duel(strats[a], strats[b], VC, VO, per, graine=rng.randint(0, 10**9))
    duels.append({"a": a, "b": b, "gagnant": a if g else b, **det, "periode": per})
    print(f"{a} {det['res_a']['rendement_pct']:+.1f} %  vs  {b} {det['res_b']['rendement_pct']:+.1f} %  -> {a if g else b}")

# correction après le tour (ce que les IA « pensent » de leur défaite ou victoire)
corrections = {}
for d in duels:
    for moi, lui, cle, cle2 in [(d["a"], d["b"], "res_a", "res_b"), (d["b"], d["a"], "res_b", "res_a")]:
        if moi == "MONKEY":
            continue
        r, o = d[cle], d[cle2]
        retour = (f"Result of your first duel: your money went from 1000 to {r['final']:.0f} ({r['rendement_pct']:+.1f}%), "
                  f"worst drop {r['pire_baisse_pct']:.1f}%. Your opponent ended at {o['final']:.0f} ({o['rendement_pct']:+.1f}%). "
                  f"You {'WON' if d['gagnant'] == moi else 'LOST'}. Your strategy was: {json.dumps(strats[moi])}")
        s, txt = ia.ecrire_strategie(moi, retour)
        corrections[moi] = M.nettoyer(s)

# la vraie question : chaque stratégie bat-elle un singe ? (200 périodes)
honnete = {j: M.contre_singes(strats[j], VC, VO, n=200) for j in JOUEURS}

(SORTIE / "resultats.json").write_text(json.dumps({"strategies": strats, "corrections": corrections, "duels": duels,
                                                   "contre_singes": honnete, "brut": brut}, indent=1, ensure_ascii=False))
L = ["# Petit essai ép. 4 (4 joueurs, 1 tour)", "", "Argent fictif, vraies données passées masquées, aucun courtier.", "",
     "## Les stratégies écrites par les IA", "", "| Joueur | Nom choisi | Stratégie | Devise |", "|---|---|---|---|"]
for j, s in strats.items():
    L.append(f"| {j} | {s['name']} | {s['signal']}, {s['lookback_days']} j, {s['top_n']} actions, tous les {s['rebalance_days']} j, "
             f"stop {s['stop_loss_pct']} %, filtre marché {s['market_filter']} | {s['motto']} |")
L += ["", "## Tour 1", ""]
for d in duels:
    L.append(f"- {d['a']} **{d['res_a']['rendement_pct']:+.1f} %** contre {d['b']} **{d['res_b']['rendement_pct']:+.1f} %** → gagnant : **{d['gagnant']}**")
L += ["", "## Après le tour, les IA ont corrigé :", ""]
for j, s in corrections.items():
    avant = strats[j]
    chg = [k for k in s if k not in ("name", "motto") and s[k] != avant[k]]
    L.append(f"- {j} : {'rien changé' if not chg else ', '.join(f'{k} {avant[k]} → {s[k]}' for k in chg)} · « {s['motto']} »")
L += ["", "## La réponse honnête : bat-il un singe ? (200 périodes au hasard ; hasard pur ≈ 50 %)", "",
      "| Joueur | Bat le singe | Marge | Rendement moyen sur 3 mois |", "|---|---|---|---|"]
for j, r in honnete.items():
    L.append(f"| {j} | {r['bat_le_singe_pct']} % | ± {r['marge_pct']} | {r['rendement_moyen_pct']:+.2f} % |")
(SORTIE / "RESULTATS.md").write_text("\n".join(L) + "\n")
print((SORTIE / "RESULTATS.md").read_text())
