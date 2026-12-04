"""Télécharge une fois les prix quotidiens (Yahoo, gratuit) de 40 grandes actions US, 2010-2025, ajustés (splits, dividendes).
Les noms sont ensuite MASQUÉS par le moteur : aucune IA ne voit un nom ni une date."""
import yfinance as yf
from pathlib import Path
ACTIONS = ["AAPL","MSFT","AMZN","GOOGL","JPM","JNJ","XOM","PG","KO","PEP","WMT","HD","DIS","INTC","CSCO","ORCL","IBM","MRK","PFE","CVX",
           "BA","CAT","MMM","GE","F","GM","T","VZ","NKE","MCD","SBUX","COST","NVDA","AMD","ADBE","CRM","NFLX","BAC","C","GS"]
d = yf.download(ACTIONS, start="2010-01-01", end="2025-12-31", auto_adjust=True, progress=False)
o, c = d["Open"].dropna(axis=1, how="all"), d["Close"].dropna(axis=1, how="all")
Path("donnees").mkdir(exist_ok=True)
o.to_csv("donnees/ouverture.csv"); c.to_csv("donnees/cloture.csv")
print(c.shape, c.index[0].date(), c.index[-1].date(), "manquants:", int(c.isna().sum().sum()))
