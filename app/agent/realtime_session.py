"""OpenAI Realtime (GA) session helpers — transport-agnostic so the same session
config + event handling serves the Twilio bridge and the WebRTC fallback (docs/06).

Uses the GA payload shape (nested audio.{input,output}, audio/pcmu, output_modalities,
response.output_audio.delta) per docs/research/realtime_twilio.md — NOT the beta demo shape.
"""
import json

import websockets

from app.config import settings

REALTIME_URL = "wss://api.openai.com/v1/realtime?model={model}"


async def connect_realtime():
    return await websockets.connect(
        REALTIME_URL.format(model=settings.realtime_model),
        additional_headers={"Authorization": f"Bearer {settings.openai_api_key}"},
        max_size=None,
    )


def session_update(instructions: str, tools: list[dict]) -> dict:
    return {
        "type": "session.update",
        "session": {
            "type": "realtime",
            "instructions": instructions,
            "output_modalities": ["audio"],
            "audio": {
                "input": {
                    "format": {"type": "audio/pcmu"},
                    # more sensitive VAD: lower threshold hears quieter/earlier speech,
                    # more prefix padding avoids clipping the caller's first word,
                    # shorter end-silence makes turn-taking feel snappier.
                    "turn_detection": {"type": "server_vad",
                                       "threshold": settings.vad_threshold,
                                       "prefix_padding_ms": 400,
                                       "silence_duration_ms": settings.vad_silence_ms,
                                       "create_response": True, "interrupt_response": True},
                    "transcription": {"model": "gpt-4o-transcribe", "language": "en"},
                },
                "output": {"format": {"type": "audio/pcmu"}, "voice": settings.realtime_voice},
            },
            "tools": tools,
            "tool_choice": "auto",
        },
    }


def greeting_request(opening_hint: str) -> dict:
    """Ask the agent to speak first (lowest latency vs a TwiML <Say>)."""
    return {"type": "response.create",
            "response": {"instructions": f"Greet the caller now. {opening_hint}"}}


class Transcript:
    """Accumulates user + assistant turns from Realtime transcription events."""

    def __init__(self):
        self.turns: list[dict] = []

    def user(self, text: str):
        if text and text.strip():
            self.turns.append({"role": "user", "text": text.strip()})

    def assistant(self, text: str):
        if text and text.strip():
            self.turns.append({"role": "assistant", "text": text.strip()})

    def render(self) -> str:
        return "\n".join(f"{t['role'].capitalize()}: {t['text']}" for t in self.turns)
