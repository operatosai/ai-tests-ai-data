"""Tests du moteur (ép. 4). Lancer : python test_moteur.py"""
import random
import pandas as pd, numpy as np
import moteur as M

ok = 0
def verifier(nom, cond):
    global ok
    assert cond, nom
    ok += 1; print("OK   ", nom)

# marché fictif : action 0 monte, action 1 baisse, les autres plates
n = 400
idx = pd.RangeIndex(n)
C = pd.DataFrame({f"s{j}": np.full(n, 100.0) for j in range(10)}, index=idx)
C["s0"] = 100 * 1.01 ** np.arange(n); C["s1"] = 100 * 0.99 ** np.arange(n)
O = C.copy()
per = {"debut": 250, "jours": 60, "actions": list(C.columns), "rechauffe": 200}

mom = M.nettoyer({"signal": "momentum", "lookback_days": 20, "top_n": 1, "rebalance_days": 5})
rev = M.nettoyer({"signal": "mean_reversion", "lookback_days": 20, "top_n": 1, "rebalance_days": 5})
cm, _ = M.simuler(mom, C, O, per); cr, _ = M.simuler(rev, C, O, per)
verifier("momentum achète la hausse et gagne", cm[-1] > 1500)
verifier("mean reversion achète la baisse et perd", cr[-1] < 600)
verifier("courbe = jours + 1 valeurs, départ 1 000 $", len(cm) == 61 and abs(cm[0] - 1000) < 1e-9)

stop = M.nettoyer({"signal": "mean_reversion", "lookback_days": 20, "top_n": 1, "rebalance_days": 20, "stop_loss_pct": 5})
cs, _ = M.simuler(stop, C, O, per)
verifier("le stop de 5 % limite la perte", cs[-1] > cr[-1])

# pas de regard vers le futur : changer le prix du DERNIER jour ne change pas les décisions d'avant
C2 = C.copy(); C2.iloc[per["debut"] + 60:] *= 3
a, _ = M.simuler(mom, C, O, per); b, _ = M.simuler(mom, C2, O, per)
verifier("aucun regard vers le futur", a[:-1] == b[:-1])

# frais : acheter et garder une action plate perd seulement les frais
plat = {"debut": 250, "jours": 60, "actions": [f"s{j}" for j in range(2, 10)], "rechauffe": 200}
bh = M.nettoyer({"signal": "buy_and_hold", "top_n": 1})
cb, ordres = M.simuler(bh, C, O, plat)
verifier("acheter-garder sur plat = moins les frais seulement", 999.0 < cb[-1] < 1000 and ordres == 1)

# filtre de marché : marché qui baisse = tout en liquide
Cb = C.copy()
for c in Cb.columns: Cb[c] = 100 * 0.995 ** np.arange(n)
filt = M.nettoyer({"signal": "momentum", "top_n": 3, "rebalance_days": 1, "market_filter": True})
cf, of = M.simuler(filt, Cb, Cb, per)
verifier("filtre de marché : reste en liquide quand tout baisse", of == 0 and abs(cf[-1] - 1000) < 1e-6)

# nettoyage : une IA qui écrit n'importe quoi donne une stratégie valide
s = M.nettoyer({"signal": "yolo", "top_n": 99, "lookback_days": "abc", "stop_loss_pct": -4})
verifier("stratégie invalide corrigée", s["signal"] == "buy_and_hold" and s["top_n"] == 5 and s["lookback_days"] == 20 and s["stop_loss_pct"] == 0)

# vraies données : tournoi complet à 16, reproductible
import pathlib
d = pathlib.Path("donnees")
VC = pd.read_csv(d / "cloture.csv", index_col=0, parse_dates=True); VO = pd.read_csv(d / "ouverture.csv", index_col=0, parse_dates=True)
rng = random.Random(3)
st = {f"P{k}": M.singe(rng) for k in range(16)}
ch1, t1 = M.tournoi(st, VC, VO, random.Random(5)); ch2, t2 = M.tournoi(st, VC, VO, random.Random(5))
verifier("tournoi de 16 = 4 tours, 15 duels", len(t1) == 4 and sum(len(t) for t in t1) == 15)
verifier("même graine = même champion", ch1 == ch2)
verifier("chaque duel : même période pour les deux joueurs", all(len(m["courbe_a"]) == len(m["courbe_b"]) == 64 for t in t1 for m in t))
r = M.contre_singes(M.singe(random.Random(9)), VC, VO, n=60)
verifier("un singe contre des singes ≈ 50 % (dans la marge)", abs(r["bat_le_singe_pct"] - 50) <= r["marge_pct"] + 10)
print(f"\nTOUT PASSE ({ok} vérifications)")
