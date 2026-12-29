# Studiecoach Claude Certified Architect - Foundations

Een coach in je terminal. Hij stelt oefenvragen, legt antwoorden uit in het Nederlands
en onthoudt per examendomein hoe goed je scoort.

## Het plan: hoe zit het in elkaar?

| Stap | Bestand | Wat doet het? |
|---|---|---|
| 1. Gedrag | `instructies.md` | Vertelt in gewone taal hoe de coach zich gedraagt. Aanpassen kan zonder code. |
| 2. Geheugen | `voortgang.py` | Bewaart scores in `voortgang.json` en telt ze op. Hier zit geen AI in. |
| 3. Agent | `coach.py` | Verbindt Claude, het geheugen en de chat. |
| 4. Veiligheid | `.env`, `.gitignore` | Je API-key staat in `.env`. Git slaat dat bestand over. |
| 5. Controle | `test_voortgang.py` | Controleert automatisch of het geheugen klopt. |

Wat er gebeurt als je een antwoord typt:

1. `coach.py` stuurt je antwoord naar Claude.
2. Claude beoordeelt het en vraagt om de tool `sla_resultaat_op`.
3. Jouw computer voert die tool uit en meldt aan Claude dat het gelukt is.
4. Claude schrijft de uitleg en de volgende vraag.

Dit heen en weer heet de *agentic loop*. Het is een kernonderwerp van domein 1.

## Installeren

Typ de opdrachten in een terminal: op Windows het programma PowerShell, op een Mac het
programma Terminal.

### Stap 1: controleer Python

Je hebt Python 3.10 of nieuwer nodig ([downloaden](https://www.python.org/downloads/)).

```
py --version         # Windows
python3 --version    # Mac of Linux
```

### Stap 2: installeer de onderdelen

Open eerst de map `studiecoach` in de terminal met `cd`. De eerste opdracht hieronder maakt
een afgesloten omgeving (`.venv`), zodat dit project de rest van je computer niet beïnvloedt.

Windows:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Blokkeert Windows de tweede opdracht? Voer dan eerst
`Set-ExecutionPolicy -Scope Process RemoteSigned` uit.

Mac of Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Stap 3: stel je API-key in

Een API-key is een geheim wachtwoord waarmee het programma op jouw kosten Claude gebruikt.

1. Maak een key aan in de [Claude Console](https://platform.claude.com/). Gebruik van de API
   wordt apart afgerekend.
2. Kopieer het voorbeeldbestand: `copy .env.example .env` (Windows) of
   `cp .env.example .env` (Mac of Linux).
3. Open `.env` in een teksteditor en plak je key achter `ANTHROPIC_API_KEY=`.

Zet je key nooit in een `.py`-bestand, een chat of op GitHub. Is dat toch gebeurd? Trek de key
dan meteen in via de Console en maak een nieuwe.

### Stap 4: start de coach

```
python coach.py
```

Typ `stop` om te stoppen. De volgende keer, in een nieuwe terminal, hoef je alleen de map te
openen, de omgeving te activeren (de tweede opdracht van stap 2) en de coach te starten.

Dingen om te vragen:

- `Doe een startmeting`
- `Geef me 5 vragen over domein 2`
- `Leg uit wat een hook is`
- `Waar moet ik nog aan werken?`

## Goed om te weten

- **Kosten:** na elk antwoord zie je de geschatte kosten. Een sessie stopt rond $1. Dat bedrag
  staat bovenin `coach.py` bij `MAX_KOSTEN_USD`.
- **Ander model:** standaard gebruikt de coach Claude Opus 5.6. Een goedkoper model kies je in
  `.env` met `COACH_MODEL=claude-sonnet-5-6`.
- **Geheugen:** de coach onthoudt je scores, maar niet het vorige gesprek. Opnieuw beginnen? Verwijder
  `voortgang.json`.
- **Wat de coach mag:** scores lezen en opslaan, en pagina's lezen op code.claude.com en
  platform.claude.com. Hij kan geen andere bestanden op je computer lezen.
- **Fouten:** de coach kan zich vergissen. Controleer twijfelgevallen in de
  [documentatie](https://code.claude.com/docs/en/overview) en de officiële examengids.

## Tests

```
python -m unittest
```

Dit kost niets en heeft geen API-key nodig.

## De coach zelf als lesstof

| Begrip | Waar zie je het? | Domein |
|---|---|---|
| Agentic loop | `stuur_bericht` in `coach.py` | 1 |
| Toolbeschrijvingen, MCP en `is_error` | de functies met `@tool` | 2 |
| Regels afdwingen met code in plaats van een prompt | `allowed_tools` en `permission_mode` | 1 en 2 |
| JSON-schema | de invoer van `sla_resultaat_op` | 4 |
| Feiten buiten het gesprek bewaren | `voortgang.py` | 5 |
