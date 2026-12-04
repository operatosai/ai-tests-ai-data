# Episode 4: AI vs AI, who's the best trader? (the honest answer)

Video: https://youtu.be/fVXNdOY2kMg

12 AIs and 4 "monkeys" (random strategies) played a knockout trading tournament with **fake money** (1,000 fake dollars each) on **real past daily prices** of 40 large US stocks (2010-2025). Stock names and dates were hidden from the AIs.

- **AIs:** Claude Opus, Sonnet and Haiku (5.5 family, Claude Code CLI `claude -p`, no tools, no memory), plus local models through Ollama: Hermes 3, Mistral, Gemma 4, Llama 3.2, Phi-4 mini, and Hermes 3 with 4 different personalities (cautious, aggressive, trend, contrarian).
- Each AI wrote its strategy **once** as a small JSON rule set. The same engine applied every rule set day by day: decision on the close of day t, order filled at the open of day t+1, 0.05% fee per buy or sell, never any look at the future.
- Duels last 63 trading days (about 3 months); both players get the same period and the same 10 masked stocks. Winners could revise their strategy after each round.
- Then the honest part: **100 replayed tournaments** (starting strategies, new monkeys each time) and **each strategy against 300 random monkeys**.

## The files

| Path | What it is |
|---|---|
| `moteur.py` | The engine: strategy schema, cleaning, daily simulation, duels, tournament, replays, monkey test. |
| `ia.py` | The exact prompts sent to every AI and how they were called. |
| `tournoi_complet.py` | The full tournament script (16 players, 100 replays, 300-monkey test). |
| `complet/resultats.json` | Everything logged: starting strategies, every revision, every raw AI answer (`brut`), every duel with both value curves, the 100 replays and the monkey test. |
| `complet/RESULTATS.md` | Human-readable summary generated from that file. |
| `complet/journal.log` | The run log. |
| `essai.py`, `essai/` | The small pilot run (4 players, 1 round) done before the full tournament. |
| `donnees.py` | Downloads the same adjusted daily prices (Yahoo Finance via `yfinance`). The price files are not redistributed here. |
| `test_moteur.py` | Engine tests (no look-ahead, fees, stop-loss, market filter, tournament size, monkey ≈ 50 %). |

## Read this before drawing conclusions
- **Survivorship bias:** the 40 stocks are big companies *today*. That favours buying and holding winners.
- One tournament is one roll of the dice. In the 100 replays, the 4 monkeys together won 28 times; the best single AI (Claude Opus) won 16.
- Each AI wrote one simple rule set; duels are short (3 months). This tests these rule sets, not trading skill in general.
- Fake money only. Nothing was connected to a broker. **Not financial advice.**

Found a mistake in how we counted? Open an issue. We will fix it and say so.
