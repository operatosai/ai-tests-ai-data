"""Les joueurs IA de l'ép. 4 : chacun écrit sa stratégie (JSON), puis la corrige après un tour.
Claude par `claude -p` isolé (abonnement Max, 0 $, sans outils ni mémoire) ; les autres par ollama en local."""
import json
import re
import subprocess
import time
import urllib.request

from moteur import SCHEMA

CLAUDE = {"claude-opus": "claude-opus-5-5", "claude-sonnet": "claude-sonnet-5-5", "claude-haiku": "claude-haiku-5-5"}
PERSONNALITES = {
    "cautious": "You are a very cautious investor: protecting the money matters more to you than big gains.",
    "aggressive": "You are an aggressive investor: you want the biggest possible gain and accept big swings.",
    "trend": "You believe strongly in following trends: what goes up keeps going up.",
    "contrarian": "You are a contrarian: you think crowds overreact and prices come back.",
}

REGLES = """You are entering a trading tournament against other AIs. The money is FAKE (1,000 dollars) and the test uses real
past daily prices of 10 large US stocks. You will not see names or dates: the stocks are anonymous.
Each duel lasts 63 trading days (about 3 months). The player with more money at the end wins the duel; losers are out.
Trading costs 0.05% per buy or sell. You cannot see the future: decisions use only past prices.

You do not trade by hand. You write your strategy ONCE as rules, in this exact JSON format:
""" + SCHEMA + """

Answer with the JSON object only, no other text."""


def extraire_json(txt):
    m = re.search(r"\{.*\}", txt or "", re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        # petites erreurs fréquentes des modèles locaux : virgule finale
        try:
            return json.loads(re.sub(r",\s*}", "}", m.group(0)))
        except json.JSONDecodeError:
            return None


def demander_claude(modele, systeme, prompt):
    for essai in range(3):
        r = subprocess.run(["claude", "-p", "--model", modele, "--system-prompt", systeme, "--tools", "", "--strict-mcp-config",
                            "--setting-sources", "", "--no-session-persistence", "--exclude-dynamic-system-prompt-sections",
                            "--effort", "low", "--output-format", "json"], input=prompt, capture_output=True, text=True,
                           timeout=300, cwd="/tmp")
        try:
            d = json.loads(r.stdout)
            if not d.get("is_error") and d.get("result"):
                return d["result"].strip()
        except json.JSONDecodeError:
            pass
        time.sleep(10 * (essai + 1))
    return ""


def demander_ollama(modele, systeme, prompt):
    corps = json.dumps({"model": modele, "system": systeme, "prompt": prompt, "stream": False, "think": False, "format": "json",
                        "keep_alive": "2m", "options": {"num_predict": 400, "temperature": 0.7}}).encode()
    r = urllib.request.Request("http://localhost:11434/api/generate", corps, {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(r, timeout=900).read()).get("response", "").strip()


def joueur(nom):
    """nom : 'claude-opus' / 'hermes3' / 'hermes3:cautious' … -> (fonction, modèle, consigne système)."""
    base, _, perso = nom.partition(":")
    systeme = "You are an AI taking part in a fair, fake-money test." + (" " + PERSONNALITES[perso] if perso else "")
    if base in CLAUDE:
        return lambda p: demander_claude(CLAUDE[base], systeme, p)
    return lambda p: demander_ollama(base, systeme, p)


def ecrire_strategie(nom, retour=None):
    """retour : texte du résultat du tour précédent (pour la correction). Rend (stratégie brute, texte brut)."""
    p = REGLES
    if retour:
        p += "\n\n" + retour + "\nYou may keep or change your strategy for the next duel. Answer with the full JSON object only."
    txt = joueur(nom)(p)
    return extraire_json(txt), txt
