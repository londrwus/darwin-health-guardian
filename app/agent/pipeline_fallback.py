"""Fallback voice pipeline (docs/06 §Fallbacks, G6.7): Whisper → DeepSeek → TTS.

Used if the OpenAI Realtime bridge is unavailable at the venue. Slower (~2-3s/turn)
but keeps the demo alive. Transport-swappable: the browser WebRTC path (in-app call
button) reuses the SAME Realtime session via an ephemeral client secret minted below.
"""
import httpx

from app.config import settings
from app.llm import deepseek_stream, openai_client
from app.logging_setup import log


async def transcribe(audio_bytes: bytes, filename: str = "audio.wav") -> str:
    resp = await openai_client.audio.transcriptions.create(
        model="gpt-4o-transcribe", file=(filename, audio_bytes))
    return resp.text


async def reply(user_text: str, system_prompt: str) -> str:
    out = []
    # keep replies short so a fallback turn stays near the ~3s budget
    brief = system_prompt + "\n\nKeep your spoken reply to 1-2 short sentences."
    async for delta in deepseek_stream(brief, user_text, max_tokens=90, temperature=0.4):
        out.append(delta)
    return "".join(out).strip()


async def tts(text: str, voice: str = "alloy") -> bytes:
    resp = await openai_client.audio.speech.create(
        model="gpt-4o-mini-tts", voice=voice, input=text, response_format="wav")
    return await resp.aread() if hasattr(resp, "aread") else resp.read()


async def run_turn(audio_bytes: bytes, system_prompt: str) -> dict:
    """One fallback turn: audio in → transcript → reply → audio out."""
    user_text = await transcribe(audio_bytes)
    reply_text = await reply(user_text, system_prompt)
    audio_out = await tts(reply_text)
    log.info("fallback_turn", user_chars=len(user_text), reply_chars=len(reply_text),
             audio_bytes=len(audio_out))
    return {"user_text": user_text, "reply_text": reply_text, "audio": audio_out}


async def mint_webrtc_client_secret(instructions: str) -> dict:
    """Ephemeral client secret for the browser WebRTC in-app call (docs/06 fallback).
    The browser uses this to open the SAME Realtime session client-side."""
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.post(
            "https://api.openai.com/v1/realtime/client_secrets",
            headers={"Authorization": f"Bearer {settings.openai_api_key}"},
            json={"session": {"type": "realtime", "model": settings.realtime_model,
                              "instructions": instructions,
                              "audio": {"output": {"voice": settings.realtime_voice}}}})
        r.raise_for_status()
        return r.json()
