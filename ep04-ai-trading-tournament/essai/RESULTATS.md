# Petit essai ép. 4 (4 joueurs, 1 tour)

Argent fictif, vraies données passées masquées, aucun courtier.

## Les stratégies écrites par les IA

| Joueur | Nom choisi | Stratégie | Devise |
|---|---|---|---|
| claude-sonnet | Steady Trend | momentum, 60 j, 3 actions, tous les 10 j, stop 8.0 %, filtre marché True | Ride the strongest medium-term winners in an uptrend, cut losers early, and keep trading costs low. |
| claude-haiku | Calm Compounders | low_volatility, 60 j, 3 actions, tous les 10 j, stop 10.0 %, filtre marché True | Hold the steadiest large-cap names that are trending up, rotating every few weeks and stepping aside to cash when the broad market weakens. |
| hermes3 | Consistent Gains | mean_reversion, 30 j, 3 actions, tous les 10 j, stop 10.0 %, filtre marché True | Sustain growth through careful selection and long-term investment |
| MONKEY | Monkey 754 | random, 19 j, 1 actions, tous les 9 j, stop 0.0 %, filtre marché False | I pick at random. |

## Tour 1

- claude-sonnet **+3.8 %** contre MONKEY **+7.5 %** → gagnant : **MONKEY**
- claude-haiku **+3.0 %** contre hermes3 **+6.4 %** → gagnant : **hermes3**

## Après le tour, les IA ont corrigé :

- claude-sonnet : lookback_days 60 → 40, top_n 3 → 2, market_filter True → False, stop_loss_pct 8.0 → 10.0 · « Concentrate on the strongest recent winners in an uptrend and let profits run with a loose stop. »
- claude-haiku : signal low_volatility → momentum, lookback_days 60 → 40, top_n 3 → 2, trend_filter_days 50 → 20, market_filter True → False, stop_loss_pct 10.0 → 8.0 · « Buy the two strongest recent risers and hold them while they stay in an uptrend, so we ride big winners instead of sitting in cash. »
- hermes3 : signal mean_reversion → momentum, lookback_days 30 → 60, top_n 3 → 2, rebalance_days 10 → 20, trend_filter_days 50 → 100, market_filter True → False, stop_loss_pct 10.0 → 15.0, take_profit_pct 25.0 → 50.0 · « Maximize gains by adapting to market trends and leveraging momentum »

## La réponse honnête : bat-il un singe ? (200 périodes au hasard ; hasard pur ≈ 50 %)

| Joueur | Bat le singe | Marge | Rendement moyen sur 3 mois |
|---|---|---|---|
| claude-sonnet | 53.5 % | ± 7.1 | +3.20 % |
| claude-haiku | 51.0 % | ± 7.1 | +2.03 % |
| hermes3 | 49.0 % | ± 7.1 | +1.58 % |
| MONKEY | 53.0 % | ± 7.1 | +3.17 % |
