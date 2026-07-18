"""LLM clients. DeepSeek = ALL text reasoning. OpenAI = voice (Realtime) + Whisper only."""
import asyncio
import json

from openai import AsyncOpenAI

from app.config import settings
from app.logging_setup import log

deepseek = AsyncOpenAI(
    api_key=settings.deepseek_api_key,
    base_url=settings.deepseek_base_url,
    timeout=60.0,
    max_retries=2,
)

openai_client = AsyncOpenAI(api_key=settings.openai_api_key, timeout=60.0, max_retries=2)


async def deepseek_json(system: str, user: str, max_tokens: int = 2000, temperature: float = 0.3) -> dict:
    """DeepSeek JSON mode. The word 'json' must appear in the prompt (API requirement)."""
    if "json" not in (system + user).lower():
        system += " Respond in JSON."
    for attempt in range(3):
        try:
            resp = await deepseek.chat.completions.create(
                model=settings.deepseek_model,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                response_format={"type": "json_object"},
                max_tokens=max_tokens,
                temperature=temperature,
            )
            content = resp.choices[0].message.content
            if not content:  # known deepseek json-mode quirk: occasional empty content
                raise ValueError("empty content")
            return json.loads(content)
        except (json.JSONDecodeError, ValueError) as e:
            log.warning("deepseek_json_retry", attempt=attempt, error=str(e))
            if attempt == 2:
                raise
    raise RuntimeError("unreachable")


async def deepseek_stream(system: str, user: str, max_tokens: int = 2000, temperature: float = 0.4):
    """Yields text deltas from DeepSeek (for SSE narrative streaming)."""
    stream = await deepseek.chat.completions.create(
        model=settings.deepseek_model,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        max_tokens=max_tokens,
        temperature=temperature,
        stream=True,
    )
    async for chunk in stream:
        delta = chunk.choices[0].delta.content if chunk.choices else None
        if delta:
            yield delta


async def _smoke() -> None:
    reply = await deepseek_json(
        "You are a health assistant. Respond in JSON.",
        'Reply with {"ok": true, "model": "<your model name>"}',
    )
    print("deepseek:", json.dumps(reply))
    models = await openai_client.models.list()
    realtime = [m.id for m in models.data if "realtime" in m.id]
    print("openai models:", len(models.data), "realtime:", realtime[:5])


if __name__ == "__main__":
    import sys

    if "--smoke" in sys.argv:
        asyncio.run(_smoke())
