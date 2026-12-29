"""Het geheugen van de coach: scores bewaren en samenvatten.

Dit bestand gebruikt geen AI. Rekenen en opslaan laten we aan gewone code
over, omdat die altijd hetzelfde, controleerbare resultaat geeft.
"""

import json
import os
from datetime import date
from pathlib import Path

DOMEINEN = {
    1: "Agentic Architecture & Orchestration",
    2: "Tool Design & MCP Integration",
    3: "Claude Code Configuration & Workflows",
    4: "Prompt Engineering & Structured Output",
    5: "Context Management & Reliability",
}


def lees_resultaten(bestand: Path) -> list[dict]:
    """Geef alle bewaarde resultaten, of een lege lijst als er nog niets is."""
    if not bestand.exists():
        return []
    return json.loads(bestand.read_text(encoding="utf-8"))


def voeg_resultaat_toe(bestand: Path, domein: int, onderwerp: str, goed: bool) -> None:
    """Bewaar het resultaat van één oefenvraag."""
    resultaten = lees_resultaten(bestand)
    resultaten.append(
        {
            "datum": date.today().isoformat(),
            "domein": domein,
            "onderwerp": onderwerp,
            "goed": goed,
        }
    )
    # Eerst naar een tijdelijk bestand schrijven en dat daarna omwisselen.
    # Zo blijft de oude versie heel als het programma halverwege stopt.
    tijdelijk = bestand.with_name(bestand.name + ".tmp")
    tijdelijk.write_text(
        json.dumps(resultaten, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    os.replace(tijdelijk, bestand)


def maak_samenvatting(resultaten: list[dict]) -> str:
    """Maak een leesbaar overzicht: score per domein en de laatste fouten."""
    if not resultaten:
        return "Er zijn nog geen resultaten bewaard."

    regels = []
    for nummer, naam in DOMEINEN.items():
        van_domein = [r for r in resultaten if r["domein"] == nummer]
        if not van_domein:
            regels.append(f"{nummer}. {naam}: nog niet geoefend")
            continue
        aantal_goed = sum(r["goed"] for r in van_domein)
        percentage = round(100 * aantal_goed / len(van_domein))
        regels.append(
            f"{nummer}. {naam}: {aantal_goed} van {len(van_domein)} goed ({percentage}%)"
        )

    fouten = [r for r in resultaten if not r["goed"]]
    if fouten:
        regels.append("Laatste fouten:")
        for r in fouten[-10:]:
            regels.append(f"- {r['datum']}, domein {r['domein']}: {r['onderwerp']}")
    return "\n".join(regels)
