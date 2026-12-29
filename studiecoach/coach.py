"""Studiecoach voor het examen Claude Certified Architect - Foundations.

Starten: python coach.py
"""

import asyncio
import os
import sys
from pathlib import Path

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    ClaudeSDKError,
    ResultMessage,
    TextBlock,
    create_sdk_mcp_server,
    tool,
)
from dotenv import load_dotenv

from voortgang import lees_resultaten, maak_samenvatting, voeg_resultaat_toe

MAP = Path(__file__).resolve().parent
VOORTGANG_BESTAND = MAP / "voortgang.json"
STANDAARD_MODEL = "claude-opus-5-6"
MAX_KOSTEN_USD = 1.00  # De coach stopt als een sessie ongeveer dit bedrag kost.


# --- Stap 1: eigen tools -------------------------------------------------
# Een tool is een functie die Claude mag aanroepen. Claude kiest zelf wanneer,
# op basis van de beschrijving. Die moet dus duidelijk zijn.


def tekst(inhoud: str, fout: bool = False) -> dict:
    """Zet tekst in de vorm die Claude van een tool verwacht."""
    return {"content": [{"type": "text", "text": inhoud}], "is_error": fout}


@tool(
    "toon_voortgang",
    "Geeft de score per examendomein en de laatste fouten van de gebruiker. "
    "Gebruik dit aan het begin van een gesprek en als de gebruiker naar de "
    "voortgang vraagt.",
    {},
)
async def toon_voortgang(args: dict) -> dict:
    try:
        return tekst(maak_samenvatting(lees_resultaten(VOORTGANG_BESTAND)))
    except (OSError, ValueError) as fout:
        return tekst(f"De voortgang kon niet worden gelezen: {fout}", fout=True)


@tool(
    "sla_resultaat_op",
    "Bewaart het resultaat van één oefenvraag. Gebruik dit precies één keer per "
    "vraag, nadat de gebruiker heeft geantwoord. Niet gebruiken voor uitleg of "
    "vragen zonder antwoord.",
    {
        "type": "object",
        "properties": {
            "domein": {
                "type": "integer",
                "minimum": 1,
                "maximum": 5,
                "description": "Nummer van het examendomein, 1 tot en met 5.",
            },
            "onderwerp": {
                "type": "string",
                "description": "Kort onderwerp, bijvoorbeeld 'hooks versus prompts'.",
            },
            "goed": {
                "type": "boolean",
                "description": "true als het antwoord van de gebruiker juist was.",
            },
        },
        "required": ["domein", "onderwerp", "goed"],
    },
)
async def sla_resultaat_op(args: dict) -> dict:
    try:
        voeg_resultaat_toe(
            VOORTGANG_BESTAND, args["domein"], args["onderwerp"], args["goed"]
        )
        return tekst("Resultaat opgeslagen.")
    except (OSError, ValueError) as fout:
        return tekst(f"Het resultaat is niet opgeslagen: {fout}", fout=True)


# --- Stap 2: instellingen van de agent -----------------------------------


def maak_opties() -> ClaudeAgentOptions:
    """Bepaal welk model de coach gebruikt en wat hij wel en niet mag."""
    voortgang_server = create_sdk_mcp_server(
        name="voortgang", tools=[toon_voortgang, sla_resultaat_op]
    )
    return ClaudeAgentOptions(
        model=os.environ.get("COACH_MODEL") or STANDAARD_MODEL,
        effort="medium",
        system_prompt=(MAP / "instructies.md").read_text(encoding="utf-8"),
        cwd=MAP,
        # Van de ingebouwde tools krijgt de coach alleen WebFetch. Hij kan dus
        # geen bestanden op je computer lezen of opdrachten uitvoeren.
        tools=["WebFetch"],
        mcp_servers={"voortgang": voortgang_server},
        # Dit mag zonder toestemming te vragen...
        allowed_tools=[
            "mcp__voortgang__toon_voortgang",
            "mcp__voortgang__sla_resultaat_op",
            "WebFetch(domain:code.claude.com)",
            "WebFetch(domain:platform.claude.com)",
        ],
        # ...en al het andere wordt geweigerd.
        permission_mode="dontAsk",
        # Negeer Claude Code-instellingen die toevallig op deze computer staan.
        setting_sources=[],
        strict_mcp_config=True,
        # Probeer een mislukte aanvraag hooguit 3 keer opnieuw. Anders lijkt het
        # programma bij bijvoorbeeld een ongeldige key minutenlang te hangen.
        env={"CLAUDE_CODE_MAX_RETRIES": "3"},
        max_turns=20,
        max_budget_usd=MAX_KOSTEN_USD,
    )


# --- Stap 3: het gesprek -------------------------------------------------


async def stuur_bericht(client: ClaudeSDKClient, bericht: str) -> bool:
    """Stuur één bericht en toon het antwoord. Geeft False als het misging."""
    await client.query(bericht)
    gelukt = False
    # De SDK voert hier de "agentic loop" uit: Claude denkt na, roept zo nodig
    # een tool aan, bekijkt het resultaat en gaat door tot het antwoord klaar is.
    async for antwoord in client.receive_response():
        # Bij antwoord.error bevat de tekst een foutmelding; die tonen we hieronder.
        if isinstance(antwoord, AssistantMessage) and not antwoord.error:
            for blok in antwoord.content:
                if isinstance(blok, TextBlock):
                    print(f"\nCoach: {blok.text}")
        elif isinstance(antwoord, ResultMessage):
            gelukt = not antwoord.is_error
            if antwoord.subtype == "error_max_budget_usd":
                print(f"\nHet maximum van ${MAX_KOSTEN_USD:.2f} is bereikt.")
            elif not gelukt:
                uitleg = antwoord.result or "; ".join(antwoord.errors or [])
                print(f"\nEr ging iets mis: {uitleg or antwoord.subtype}")
            if antwoord.total_cost_usd is not None:
                print(f"\n[Geschatte kosten tot nu toe: ${antwoord.total_cost_usd:.4f}]")
    return gelukt


async def main() -> None:
    print("Studiecoach gestart. Typ 'stop' om te stoppen.")
    async with ClaudeSDKClient(options=maak_opties()) as client:
        bericht = "Begroet me kort, bekijk mijn voortgang en stel een volgende stap voor."
        while await stuur_bericht(client, bericht):
            bericht = ""
            while not bericht:  # Vraag opnieuw bij een lege regel.
                bericht = input("\nJij: ").strip()
            if bericht.lower() in {"stop", "exit", "quit"}:
                break
    print("Tot de volgende keer!")


if __name__ == "__main__":
    # Lees de key uit .env. Een key die al op je computer is ingesteld, gaat voor.
    load_dotenv(MAP / ".env")
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit(
            "Geen API-key gevonden. Kopieer .env.example naar .env en vul daar "
            "je key in. Zie README.md, stap 3."
        )
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, EOFError):
        print("\nGestopt.")
    except ClaudeSDKError as fout:
        sys.exit(f"De coach kon niet verder: {fout}")
