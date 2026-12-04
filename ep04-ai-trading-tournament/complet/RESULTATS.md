# Ép. 4 — tournoi complet

Argent fictif (1 000 $), vraies données passées (40 grandes actions US 2010-2025, noms et dates cachés aux IA), frais 0,05 %, aucun courtier. Biais connu : ce sont les grandes actions d'AUJOURD'HUI (biais du survivant, favorise l'achat).

## Les 16 joueurs

| Joueur | Nom choisi | Stratégie de départ | Devise |
|---|---|---|---|
| claude-opus | Steady Trend Riders | momentum, 90 j, 2 act., /20 j, stop 0.0 %, filtre False | Hold the two strongest medium-term winners while they stay above trend, rebalancing monthly to keep costs low. |
| claude-sonnet | Steady Trend | momentum, 60 j, 4 act., /10 j, stop 8.0 %, filtre True | Ride the strongest medium-term winners, diversified across a few stocks, and cut losses early. |
| claude-haiku | Quiet Compounders | low_volatility, 60 j, 3 act., /10 j, stop 10.0 %, filtre True | Hold the calmest of the top-rated stocks, only while the market trend is up, and cut losses fast. |
| hermes3 | Patient Profit | mean_reversion, 120 j, 3 act., /10 j, stop 20.0 %, filtre True | Ride the mean reversion and low volatility trends for consistent gains. |
| mistral | Steady Climbers | mean_reversion, 30 j, 3 act., /14 j, stop 5.0 %, filtre False | Investing in stocks with consistent growth and low volatility |
| gemma4 | Adaptive Arbitrageur | momentum, 40 j, 3 act., /7 j, stop 10.0 %, filtre True | Balance momentum chasing with mean reversion signals to capture diverse market regimes. |
| llama3.2 | AI Trader | mean_reversion, 30 j, 3 act., /7 j, stop 10.0 %, filtre False | Buy what fell most and sell when it rises |
| phi4-mini | Momentum Hunter | momentum, 10 j, 3 act., /15 j, stop 5.0 %, filtre False | Ride high waves by investing in rising stocks. |
| hermes3:cautious | Cautious Investor | mean_reversion, 50 j, 3 act., /20 j, stop 5.0 %, filtre False | Protect principal through careful selection and minimal trading |
| hermes3:aggressive | Agressive Momentum Trader | momentum, 30 j, 3 act., /5 j, stop 15.0 %, filtre False | Buy the stocks with the strongest momentum and hold them until significant profit or loss |
| hermes3:trend | Trend-Following Titans | momentum, 30 j, 5 act., /10 j, stop 15.0 %, filtre False | Ride the wave of continuous growth |
| hermes3:contrarian | ReversionRevolution | mean_reversion, 120 j, 5 act., /10 j, stop 20.0 %, filtre False | Bet on stocks showing signs of mean reversion to maximize fake money gains. |
| Monkey 1 | Monkey 1 | random, 45 j, 5 act., /17 j, stop 0.0 %, filtre False | I pick at random. |
| Monkey 2 | Monkey 2 | random, 115 j, 1 act., /8 j, stop 0.0 %, filtre False | I pick at random. |
| Monkey 3 | Monkey 3 | random, 84 j, 5 act., /14 j, stop 0.0 %, filtre False | I pick at random. |
| Monkey 4 | Monkey 4 | random, 78 j, 5 act., /16 j, stop 0.0 %, filtre False | I pick at random. |

## Tour 1

- Monkey 1 **+5.5 %** contre hermes3:cautious **+8.2 %** (2014-11-20 → 2015-02-24) → **hermes3:cautious**
- llama3.2 **-4.1 %** contre claude-haiku **+4.2 %** (2025-01-28 → 2025-04-29) → **claude-haiku**
- Monkey 4 **+4.8 %** contre gemma4 **+9.8 %** (2019-10-28 → 2020-01-29) → **gemma4**
- Monkey 2 **-5.1 %** contre phi4-mini **-9.7 %** (2018-08-06 → 2018-11-02) → **Monkey 2**
- hermes3:trend **-5.2 %** contre mistral **+1.1 %** (2018-08-22 → 2018-11-20) → **mistral**
- hermes3:contrarian **+5.0 %** contre claude-sonnet **-0.4 %** (2017-05-04 → 2017-08-03) → **hermes3:contrarian**
- hermes3:aggressive **-2.5 %** contre claude-opus **-3.7 %** (2014-01-21 → 2014-04-22) → **hermes3:aggressive**
- hermes3 **+8.2 %** contre Monkey 3 **+15.1 %** (2024-01-05 → 2024-04-08) → **Monkey 3**

## Tour 2

- hermes3:cautious **-5.8 %** contre claude-haiku **+2.7 %** (2025-07-07 → 2025-10-03) → **claude-haiku**
- gemma4 **+16.7 %** contre Monkey 2 **+36.2 %** (2020-04-01 → 2020-07-01) → **Monkey 2**
- mistral **+11.9 %** contre hermes3:contrarian **+3.4 %** (2021-08-12 → 2021-11-10) → **mistral**
- hermes3:aggressive **-8.1 %** contre Monkey 3 **-2.0 %** (2021-09-03 → 2021-12-03) → **Monkey 3**

## Tour 3

- claude-haiku **+0.1 %** contre Monkey 2 **+3.4 %** (2012-07-10 → 2012-10-08) → **Monkey 2**
- mistral **+1.7 %** contre Monkey 3 **+11.5 %** (2015-09-28 → 2015-12-28) → **Monkey 3**

## Tour 4

- Monkey 2 **-4.9 %** contre Monkey 3 **+8.3 %** (2018-04-09 → 2018-07-09) → **Monkey 3**

## Champion : Monkey 3 « Monkey 3 »

## Changements de stratégie en cours de route

- claude-haiku : low_volatility → low_volatility → low_volatility
- mistral : mean_reversion → mean_reversion → mean_reversion
- gemma4 : momentum → momentum
- hermes3:cautious : mean_reversion → mean_reversion
- hermes3:aggressive : momentum → breakout
- hermes3:contrarian : mean_reversion → mean_reversion

## La réponse honnête

**100 tournois rejoués** (stratégies de départ, nouveaux singes à chaque fois). Le champion du tournoi raconté gagne 28 fois sur 100 (hasard pur ≈ 6 sur 100 par joueur ; les 4 singes ensemble ≈ 25).

| Joueur | Victoires sur 100 |
|---|---|
| Monkeys | 28 |
| claude-opus | 16 |
| hermes3:contrarian | 8 |
| hermes3:cautious | 7 |
| phi4-mini | 7 |
| hermes3:trend | 7 |
| llama3.2 | 6 |
| hermes3 | 4 |
| claude-haiku | 4 |
| hermes3:aggressive | 4 |
| gemma4 | 4 |
| claude-sonnet | 3 |
| mistral | 2 |

**Chacun contre 300 singes** (hasard pur ≈ 50 %) :

| Joueur | Bat le singe | Marge | Rendement moyen 3 mois |
|---|---|---|---|
| hermes3:aggressive | 54.7 % | ± 5.8 | +3.95 % |
| Monkey (random strategy) | 54.7 % | ± 5.8 | +3.78 % |
| hermes3:trend | 54.0 % | ± 5.8 | +3.76 % |
| claude-opus | 53.3 % | ± 5.8 | +5.05 % |
| mistral | 53.3 % | ± 5.8 | +3.12 % |
| gemma4 | 52.7 % | ± 5.8 | +3.47 % |
| hermes3:cautious | 50.3 % | ± 5.8 | +2.91 % |
| hermes3:contrarian | 50.3 % | ± 5.8 | +3.67 % |
| phi4-mini | 47.7 % | ± 5.8 | +2.91 % |
| claude-sonnet | 47.0 % | ± 5.8 | +2.86 % |
| llama3.2 | 47.0 % | ± 5.8 | +2.52 % |
| claude-haiku | 43.3 % | ± 5.8 | +1.99 % |
| hermes3 | 43.3 % | ± 5.8 | +2.00 % |
