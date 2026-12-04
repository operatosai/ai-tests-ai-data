"""Moteur du tournoi de trading (ép. 4). Argent FICTIF, vraies données passées, rien n'est branché à un courtier.

Une stratégie = un petit fichier de règles (écrit une fois par une IA). Le moteur l'applique jour par jour,
pareil pour tous, sans jamais regarder le futur : décision avec les clôtures jusqu'au jour t, ordre exécuté
à l'ouverture du jour t+1, frais de 0,05 % par achat ou vente.
"""
import math
import random

import numpy as np
import pandas as pd

SIGNAUX = ["momentum", "mean_reversion", "low_volatility", "breakout", "buy_and_hold", "random"]
FRAIS = 0.0005
CAPITAL = 1000.0

SCHEMA = """{
  "name": "a short team name you choose",
  "motto": "one sentence that explains your strategy",
  "signal": one of "momentum" (buy what rose most), "mean_reversion" (buy what fell most), "low_volatility" (buy the calmest),
            "breakout" (buy what is closest to its recent high), "buy_and_hold" (buy and keep), "random",
  "lookback_days": integer 5 to 120 (how many past days the signal looks at),
  "top_n": integer 1 to 5 (how many stocks you hold at once, equal money in each),
  "rebalance_days": integer 1 to 20 (how often you re-pick your stocks),
  "trend_filter_days": integer 0 to 200 (0 = off; otherwise only hold a stock if its price is above its average of that many days),
  "market_filter": true or false (if true, go fully to cash when the average of all stocks is below its 50-day average),
  "stop_loss_pct": number 0 to 30 (0 = off; sell a stock that falls this % below your buy price),
  "take_profit_pct": number 0 to 100 (0 = off; sell a stock that rises this % above your buy price)
}"""


def borne(x, a, b, defaut):
    try:
        return max(a, min(b, type(defaut)(x)))
    except (TypeError, ValueError):
        return defaut


def nettoyer(s):
    """Rend toute stratégie valide (une IA peut écrire n'importe quoi) ; on garde la trace des corrections."""
    s = dict(s or {})
    propre = {
        "name": str(s.get("name") or "Nameless")[:40],
        "motto": str(s.get("motto") or "")[:200],
        "signal": s.get("signal") if s.get("signal") in SIGNAUX else "buy_and_hold",
        "lookback_days": borne(s.get("lookback_days"), 5, 120, 20),
        "top_n": borne(s.get("top_n"), 1, 5, 3),
        "rebalance_days": borne(s.get("rebalance_days"), 1, 20, 5),
        "trend_filter_days": borne(s.get("trend_filter_days"), 0, 200, 0),
        "market_filter": bool(s.get("market_filter")) if isinstance(s.get("market_filter"), bool) else False,
        "stop_loss_pct": borne(s.get("stop_loss_pct"), 0.0, 30.0, 0.0),
        "take_profit_pct": borne(s.get("take_profit_pct"), 0.0, 100.0, 0.0),
    }
    if 0 < propre["trend_filter_days"] < 5:
        propre["trend_filter_days"] = 5
    return propre


def singe(rng):
    """Un « singe » : une stratégie tirée entièrement au hasard, qui choisit aussi ses actions au hasard."""
    return nettoyer({"name": f"Monkey {rng.randint(100, 999)}", "motto": "I pick at random.", "signal": "random",
                     "lookback_days": rng.randint(5, 120), "top_n": rng.randint(1, 5), "rebalance_days": rng.randint(1, 20)})


def periode(cloture, ouverture, rng, jours=63, n_actions=10, rechauffe=200):
    """Tire une période de `jours` jours de bourse et `n_actions` actions complètes, masquées (noms et dates cachés)."""
    i = rng.randint(rechauffe, len(cloture) - jours - 2)
    tranche = cloture.iloc[i - rechauffe:i + jours + 1]
    completes = [c for c in tranche.columns if tranche[c].notna().all() and ouverture[c].iloc[i - rechauffe:i + jours + 1].notna().all()]
    choix = rng.sample(sorted(completes), n_actions)
    return {"debut": i, "jours": jours, "actions": choix, "rechauffe": rechauffe}


def simuler(strat, cloture, ouverture, per, graine=0):
    """Rend la courbe de valeur (jours+1 valeurs, en $) et le nombre d'ordres."""
    s, rng = strat, random.Random(graine)
    C = cloture[per["actions"]].to_numpy()
    O = ouverture[per["actions"]].to_numpy()
    d0 = per["debut"]
    marche = (C / C[0]).mean(axis=1)
    cash, pos, entree = CAPITAL, {}, {}
    courbe, ordres = [], 0
    for t in range(d0, d0 + per["jours"] + 1):
        valeur = cash + sum(q * C[t, j] for j, q in pos.items())
        courbe.append(valeur)
        if t == d0 + per["jours"]:
            break
        # 1. stops et prises de profit (vus à la clôture t, exécutés à l'ouverture t+1)
        a_vendre = set()
        for j in pos:
            gain = C[t, j] / entree[j] - 1
            if s["stop_loss_pct"] and gain <= -s["stop_loss_pct"] / 100:
                a_vendre.add(j)
            if s["take_profit_pct"] and gain >= s["take_profit_pct"] / 100:
                a_vendre.add(j)
        # 2. nouveau choix d'actions, tous les `rebalance_days`
        cible = None
        if (t - d0) % s["rebalance_days"] == 0 and not (s["signal"] == "buy_and_hold" and t > d0):
            L = s["lookback_days"]
            h = C[t - L:t + 1]
            if s["signal"] == "momentum":
                score = h[-1] / h[0] - 1
            elif s["signal"] == "mean_reversion":
                score = -(h[-1] / h[0] - 1)
            elif s["signal"] == "low_volatility":
                score = -np.std(np.diff(np.log(h), axis=0), axis=0)
            elif s["signal"] == "breakout":
                score = h[-1] / h.max(axis=0)
            elif s["signal"] == "random":
                score = np.array([rng.random() for _ in range(C.shape[1])])
            else:
                score = np.zeros(C.shape[1])
            ok = np.ones(C.shape[1], bool)
            if s["trend_filter_days"]:
                ok &= C[t] > C[t - s["trend_filter_days"] + 1:t + 1].mean(axis=0)
            if s["market_filter"] and marche[t] < marche[t - 49:t + 1].mean():
                ok[:] = False
            rangs = [j for j in np.argsort(-score, kind="stable") if ok[j]]
            if s["signal"] == "buy_and_hold":
                cible = set(rng.sample([j for j in range(C.shape[1]) if ok[j]], min(s["top_n"], int(ok.sum()))))
            else:
                cible = set(rangs[:s["top_n"]])
        # 3. exécution à l'ouverture t+1
        if cible is not None or a_vendre:
            garder = (cible if cible is not None else set(pos)) - a_vendre
            for j in list(pos):
                if j not in garder:
                    cash += pos.pop(j) * O[t + 1, j] * (1 - FRAIS); entree.pop(j); ordres += 1
            nouveaux = [j for j in (cible or set()) - a_vendre if j not in pos]
            if cible is not None and garder:
                # rééquilibrage : même somme dans chaque action gardée
                total = cash + sum(q * O[t + 1, j] for j, q in pos.items())
                part = total / len(garder)
                for j in list(pos):
                    ecart = pos[j] * O[t + 1, j] - part
                    if abs(ecart) > 0.02 * part:
                        cash += ecart * (1 - FRAIS) if ecart > 0 else ecart * (1 + FRAIS)
                        pos[j] -= ecart / O[t + 1, j]; ordres += 1
                for j in nouveaux:
                    q = min(part, cash) * (1 - FRAIS) / O[t + 1, j]
                    if q > 0:
                        cash -= q * O[t + 1, j] / (1 - FRAIS); pos[j] = q; entree[j] = O[t + 1, j]; ordres += 1
    return courbe, ordres


def resume(courbe):
    c = np.array(courbe)
    pic = np.maximum.accumulate(c)
    return {"final": round(float(c[-1]), 2), "rendement_pct": round(float(c[-1] / c[0] - 1) * 100, 2),
            "pire_baisse_pct": round(float(((c - pic) / pic).min()) * 100, 2)}


def duel(sa, sb, cloture, ouverture, per, graine=0):
    ca, oa = simuler(sa, cloture, ouverture, per, graine)
    cb, ob = simuler(sb, cloture, ouverture, per, graine + 1)
    ra, rb = resume(ca), resume(cb)
    a_gagne = (ra["final"], ra["pire_baisse_pct"]) >= (rb["final"], rb["pire_baisse_pct"])
    return a_gagne, {"res_a": ra, "res_b": rb, "courbe_a": [round(x, 2) for x in ca], "courbe_b": [round(x, 2) for x in cb],
                     "ordres_a": oa, "ordres_b": ob}


def tournoi(strats, cloture, ouverture, rng, jours=63):
    """strats : dict nom -> stratégie (16). Rend le champion et le détail des tours. Même période pour les deux joueurs d'un duel."""
    noms = list(strats)
    rng.shuffle(noms)
    tours = []
    while len(noms) > 1:
        suivants, matchs = [], []
        for a, b in zip(noms[::2], noms[1::2]):
            per = periode(cloture, ouverture, rng, jours)
            g, det = duel(strats[a], strats[b], cloture, ouverture, per, graine=rng.randint(0, 10**9))
            suivants.append(a if g else b)
            matchs.append({"a": a, "b": b, "gagnant": a if g else b, "periode": per, **det})
        tours.append(matchs)
        noms = suivants
    return noms[0], tours


def rejouer(strats_fixes, n_singes, cloture, ouverture, n=100, graine=1):
    """n tournois sur n tirages différents ; nouveaux singes à chaque tournoi. Rend les victoires par joueur
    (les singes sont regroupés sous « Monkeys »)."""
    rng = random.Random(graine)
    victoires = {}
    for _ in range(n):
        st = dict(strats_fixes)
        for k in range(n_singes):
            st[f"Monkey {k + 1}"] = singe(rng)
        champion, _ = tournoi(st, cloture, ouverture, rng)
        cle = "Monkeys" if champion.startswith("Monkey ") else champion
        victoires[cle] = victoires.get(cle, 0) + 1
    return victoires


def contre_singes(strat, cloture, ouverture, n=200, graine=7):
    """La vraie question : sur n périodes au hasard, combien de fois la stratégie bat-elle un singe tiré au hasard ?
    Hasard pur = environ 50 %. Rend le % de victoires et la marge d'erreur (2 écarts-types)."""
    rng = random.Random(graine)
    gagnes = 0
    rend = []
    for _ in range(n):
        per = periode(cloture, ouverture, rng)
        g, det = duel(strat, singe(rng), cloture, ouverture, per, graine=rng.randint(0, 10**9))
        gagnes += g
        rend.append(det["res_a"]["rendement_pct"])
    p = gagnes / n
    return {"bat_le_singe_pct": round(100 * p, 1), "marge_pct": round(200 * math.sqrt(0.25 / n), 1),
            "rendement_moyen_pct": round(float(np.mean(rend)), 2)}
