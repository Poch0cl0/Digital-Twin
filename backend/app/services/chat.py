"""Bilingual, deterministic commands and experimental-model help."""
import re
import unicodedata
import logging

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


def normalize(message):
    plain = unicodedata.normalize("NFKD", message.casefold())
    return " ".join(re.findall(r"[a-z0-9]+", plain.encode("ascii", "ignore").decode()))


COMMANDS = (
    (r"(?:(?:activa|pon|cambia a|enable|turn on|switch to) )?(?:modo oscuro|dark mode)", "theme", "dark"),
    (r"(?:(?:activa|pon|cambia a|enable|turn on|switch to) )?(?:modo claro|light mode)", "theme", "light"),
    (r"(?:(?:cambia (?:el idioma )?a|ponlo en|switch to|change (?:the language )?to) )?(?:ingles|english)", "language", "en"),
    (r"(?:(?:cambia (?:el idioma )?a|ponlo en|switch to|change (?:the language )?to) )?(?:espanol|spanish)", "language", "es"),
)

ACK = {
    "dark": ("Modo oscuro activado.", "Dark mode enabled."),
    "light": ("Modo claro activado.", "Light mode enabled."),
    "en": ("Idioma cambiado a inglés.", "Language changed to English."),
    "es": ("Idioma cambiado a español.", "Language changed to Spanish."),
}


def answer(message, language):
    phrase = normalize(message)
    for pattern, kind, value in COMMANDS:
        if re.fullmatch(pattern, phrase):
            reply_lang = value if kind == "language" else language
            return {"reply": ACK[value][reply_lang == "en"], "language": reply_lang,
                    "action": {"type": kind, "value": value}}

    if re.search(r"\b(dataset|nhamcs|datos|data)\b", phrase):
        replies = (
            "Digital Twin usa pacientes y recursos sintéticos. Los datos y la configuración de los escenarios están en la carpeta data del repositorio.",
            "Digital Twin uses synthetic patients and resources. The datasets and scenario settings are in the repository's data folder.",
        )
    elif re.search(r"\b(simulacion|simular|simulation|simulate|politicas|policies|fifo)\b", phrase):
        replies = (
            "El motor híbrido ABS–SD simula pacientes y recursos de urgencias. El panel sigue el estado en tiempo real y Escenarios permite explorar resultados Monte Carlo.",
            "The hybrid ABS–SD engine simulates emergency patients and resources. The dashboard tracks live state and Scenarios lets you explore Monte Carlo results.",
        )
    else:
        replies = (
            "Puedes decir «Modo oscuro», «Modo claro» o «Cambia a inglés». También puedes preguntar por la simulación o el dataset.",
            "Try “Dark mode”, “Light mode”, or “Switch to Spanish”. You can also ask about the simulation or dataset.",
        )
    return {"reply": replies[language == "en"], "language": language, "action": None}


async def assistant_reply(message, language):
    local = answer(message, language)
    key = settings.openai_api_key
    if local["action"] or not key or not key.get_secret_value().strip():
        return local

    reply_language = "Spanish" if language == "es" else "English"
    instructions = (
        f"Reply in {reply_language}, briefly and in plain language. "
        "You are an educational assistant for Digital-Twin, a hospital emergency simulation "
        "using synthetic data. Explain the dashboard, 2D floor plan, three simulation modes, "
        "patients, resources, Monte Carlo scenarios, database and audit log. "
        "Keep answers age-appropriate. Do not give clinical advice, request personal or patient "
        "information, or claim to have seen live data or performed actions. "
        "For unrelated questions, redirect to the lab."
    )
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(
                "https://api.openai.com/v1/responses",
                headers={"Authorization": f"Bearer {key.get_secret_value().strip()}"},
                json={"model": settings.openai_model, "instructions": instructions,
                      "input": message, "store": False, "max_output_tokens": 600},
            )
            response.raise_for_status()
        result = response.json()
        parts = [
            part["text"] for item in result.get("output", []) if item.get("type") == "message"
            for part in item.get("content", []) if part.get("type") == "output_text"
        ]
        if reply := "\n".join(parts).strip():
            return {**local, "reply": reply}
    except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError) as exc:
        logger.warning("OpenAI assistant unavailable (%s)", type(exc).__name__)

    notice = ("OpenAI no está disponible en este momento. " if language == "es"
              else "OpenAI is currently unavailable. ")
    return {**local, "reply": notice + local["reply"]}
