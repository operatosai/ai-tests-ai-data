"""Tournoi complet ép. 4 (go of our creator). 16 joueurs : 12 IA + 4 singes. Argent fictif.
1. chaque IA écrit sa stratégie ; 2. tableau 16 -> champion, les gagnants corrigent leur stratégie après chaque tour ;
3. 100 tournois rejoués (stratégies du départ, nouveaux singes à chaque fois) ; 4. chacun contre 300 singes.
Sortie : complet/resultats.json + complet/RESULTATS.md (+ journal.log)"""
import json
import random
import time
from pathlib import Path

import pandas as pd

import ia
import moteur as M

ICI = Path(__file__).parent
SORTIE = ICI / "complet"
SORTIE.mkdir(exist_ok=True)
VC = pd.read_csv(ICI / "donnees/cloture.csv", index_col=0, parse_dates=True)
VO = pd.read_csv(ICI / "donnees/ouverture.csv", index_col=0, parse_dates=True)
IAS = ["claude-opus", "claude-sonnet", "claude-haiku", "hermes3", "mistral", "gemma4", "llama3.2", "phi4-mini",
       "hermes3:cautious", "hermes3:aggressive", "hermes3:trend", "hermes3:contrarian"]
SINGES = ["Monkey 1", "Monkey 2", "Monkey 3", "Monkey 4"]


def log(*a):
    ligne = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a)
    print(ligne, flush=True)
    with open(SORTIE / "journal.log", "a") as f:
        f.write(ligne + "\n")


rng = random.Random(2026)
depart, brut, versions = {}, {}, {}
for j in IAS:
    t0 = time.time()
    try:
        s, txt = ia.ecrire_strategie(j)
    except Exception as e:
        s, txt = None, f"ERREUR {e}"
    depart[j] = M.nettoyer(s)
    brut[j] = txt
    versions[j] = [depart[j]]
    log(f"{j:20} {time.time() - t0:5.0f} s  « {depart[j]['name']} » {depart[j]['signal']}  json={'oui' if s else 'NON'}")
for k in SINGES:
    depart[k] = M.singe(rng)
    depart[k]["name"] = k
    versions[k] = [depart[k]]

# --- le tournoi raconté (avec corrections entre les tours) ---
actuelles = dict(depart)
noms = list(depart)
rng.shuffle(noms)
tours = []
while len(noms) > 1:
    suivants, matchs = [], []
    for a, b in zip(noms[::2], noms[1::2]):
        per = M.periode(VC, VO, rng)
        g, det = M.duel(actuelles[a], actuelles[b], VC, VO, per, graine=rng.randint(0, 10**9))
        gagnant, perdant = (a, b) if g else (b, a)
        suivants.append(gagnant)
        per_dates = {"du": str(VC.index[per["debut"]].date()), "au": str(VC.index[per["debut"] + per["jours"]].date())}
        matchs.append({"a": a, "b": b, "strat_a": actuelles[a], "strat_b": actuelles[b], "gagnant": gagnant,
                       "periode": {**per, **per_dates}, **det})
        log(f"tour {len(tours) + 1}: {a} {det['res_a']['rendement_pct']:+.1f}% vs {b} {det['res_b']['rendement_pct']:+.1f}% -> {gagnant}")
    tours.append(matchs)
    noms = suivants
    if len(noms) > 1:  # les survivants IA corrigent leur stratégie
        for m in matchs:
            moi = m["gagnant"]
            if moi in SINGES:
                continue
            lui = m["b"] if moi == m["a"] else m["a"]
            r, o = (m["res_a"], m["res_b"]) if moi == m["a"] else (m["res_b"], m["res_a"])
            retour = (f"Result of your last duel (round {len(tours)}): your money went from 1000 to {r['final']:.0f} "
                      f"({r['rendement_pct']:+.1f}%), worst drop {r['pire_baisse_pct']:.1f}%. Your opponent ended at {o['final']:.0f} "
                      f"({o['rendement_pct']:+.1f}%). You WON and go to the next round. Your strategy was: {json.dumps(actuelles[moi])}")
            try:
                s, _ = ia.ecrire_strategie(moi, retour)
                if s:
                    actuelles[moi] = M.nettoyer(s)
                    versions[moi].append(actuelles[moi])
            except Exception as e:
                log("correction ratée", moi, e)
champion = noms[0]
log("CHAMPION :", champion, "«", actuelles[champion]["name"], "»")

# --- la réponse honnête ---
log("100 tournois rejoués…")
fixes = {j: depart[j] for j in IAS}
rejeux = M.rejouer(fixes, len(SINGES), VC, VO, n=100, graine=11)
log("victoires sur 100 :", rejeux)
log("chacun contre 300 singes…")
honnete = {j: M.contre_singes(depart[j], VC, VO, n=300, graine=13) for j in IAS}
honnete["Monkey (random strategy)"] = M.contre_singes(M.singe(random.Random(5)), VC, VO, n=300, graine=13)
champ_rejeux = rejeux.get(champion if champion not in SINGES else "Monkeys", 0)

(SORTIE / "resultats.json").write_text(json.dumps({
    "depart": depart, "versions": versions, "brut": brut, "tours": tours, "champion": champion,
    "rejeux_100": rejeux, "contre_singes_300": honnete}, indent=1, ensure_ascii=False))

L = ["# Ép. 4 — tournoi complet", "", "Argent fictif (1 000 $), vraies données passées (40 grandes actions US 2010-2025, noms et dates cachés aux IA), "
     "frais 0,05 %, aucun courtier. Biais connu : ce sont les grandes actions d'AUJOURD'HUI (biais du survivant, favorise l'achat).", "",
     "## Les 16 joueurs", "", "| Joueur | Nom choisi | Stratégie de départ | Devise |", "|---|---|---|---|"]
for j, s in depart.items():
    L.append(f"| {j} | {s['name']} | {s['signal']}, {s['lookback_days']} j, {s['top_n']} act., /{s['rebalance_days']} j, "
             f"stop {s['stop_loss_pct']} %, filtre {s['market_filter']} | {s['motto']} |")
for i, t in enumerate(tours, 1):
    L += ["", f"## Tour {i}", ""]
    for m in t:
        L.append(f"- {m['a']} **{m['res_a']['rendement_pct']:+.1f} %** contre {m['b']} **{m['res_b']['rendement_pct']:+.1f} %** "
                 f"({m['periode']['du']} → {m['periode']['au']}) → **{m['gagnant']}**")
L += ["", f"## Champion : {champion} « {actuelles[champion]['name']} »", "", "## Changements de stratégie en cours de route", ""]
for j, v in versions.items():
    if len(v) > 1:
        L.append(f"- {j} : " + " → ".join(x["signal"] for x in v))
L += ["", "## La réponse honnête", "", f"**100 tournois rejoués** (stratégies de départ, nouveaux singes à chaque fois). "
      f"Le champion du tournoi raconté gagne {champ_rejeux} fois sur 100 (hasard pur ≈ 6 sur 100 par joueur ; les 4 singes ensemble ≈ 25).", "",
      "| Joueur | Victoires sur 100 |", "|---|---|"]
for k, v in sorted(rejeux.items(), key=lambda x: -x[1]):
    L.append(f"| {k} | {v} |")
L += ["", "**Chacun contre 300 singes** (hasard pur ≈ 50 %) :", "", "| Joueur | Bat le singe | Marge | Rendement moyen 3 mois |", "|---|---|---|---|"]
for k, r in sorted(honnete.items(), key=lambda x: -x[1]["bat_le_singe_pct"]):
    L.append(f"| {k} | {r['bat_le_singe_pct']} % | ± {r['marge_pct']} | {r['rendement_moyen_pct']:+.2f} % |")
(SORTIE / "RESULTATS.md").write_text("\n".join(L) + "\n")
log("FINI :", SORTIE / "RESULTATS.md")
