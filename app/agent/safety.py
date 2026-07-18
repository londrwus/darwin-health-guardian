"""Deterministic red-flag safety net (docs/06 R9).

The Realtime agent is prompted to run the 999/111 script and call `escalate` on a
red-flag symptom. This module is the BACKSTOP: a pure, model-independent scan of the
finished transcript so that if the model ever fails to escalate a clear emergency
statement, the post-call pipeline escalates anyway. Safety is a demoed feature, not a
hope that the model behaved — so it is checked twice and unit-tested exhaustively.

Kept intentionally simple and high-precision: short, unambiguous emergency phrases
(UK 999/111 framing). We would rather miss a borderline phrasing than escalate on a
false positive that cries wolf, so hedged/negated mentions are filtered out.
"""
import re

# (category, [phrase patterns]) — matched case-insensitively against the caller's words.
RED_FLAG_PATTERNS: dict[str, list[str]] = {
    "cardiac": [
        r"\bchest pain\b", r"\bpain in my chest\b", r"\btight(ness)? in my chest\b",
        r"\bcrushing (pain|feeling)\b", r"\bpain (is |'?s )?(spreading|going|radiating) (to|down|into) my (arm|jaw)\b",
    ],
    "stroke": [
        r"\bone side of my (face|body)\b", r"\bface (is )?drooping\b", r"\bdroop(ing|ed)? on one side\b",
        r"\bcan'?t (move|feel) my (arm|leg|face)\b", r"\bsudden(ly)? (weak|numb)\b",
        r"\bslurr(ing|ed) my (words|speech)\b", r"\bcan'?t speak properly\b",
    ],
    "breathing": [
        r"\bcan'?t breathe\b", r"\bcan'?t catch my breath\b", r"\bstruggling to breathe\b",
        r"\bgasping for (air|breath)\b", r"\bseverely? (short of breath|breathless)\b",
    ],
    "mental_health": [
        r"\b(kill|hurt|harm|end) (myself|my life)\b", r"\bwant to die\b",
        r"\bend (it all|my life)\b", r"\bsuicid(e|al)\b", r"\btake my own life\b",
    ],
    "anaphylaxis": [
        r"\bthroat (is )?closing\b", r"\bcan'?t swallow\b", r"\bface (is )?swelling\b",
    ],
}

# Phrases that NEGATE a nearby red flag ("no chest pain", "I don't have chest pain").
_NEGATION = re.compile(
    r"\b(no|not|without|don'?t have|didn'?t have|never had|haven'?t had|any)\b", re.I)


def _line_is_negated(line: str, match_start: int) -> bool:
    """True if a negation word appears shortly before the match on the same line."""
    window = line[max(0, match_start - 40):match_start]
    return bool(_NEGATION.search(window))


def scan_transcript(transcript: str) -> list[dict]:
    """Return red-flag hits found in the transcript.

    Each hit: {"category", "phrase", "line"}. Only the caller's (User:) turns are
    scanned when speaker labels are present, so the agent reading the 999 script back
    ("if you have chest pain...") never self-triggers.
    """
    if not transcript:
        return []
    hits: list[dict] = []
    for raw in transcript.splitlines():
        line = raw.strip()
        if not line:
            continue
        # If the line is speaker-labelled, only scan the caller's words.
        speaker, _, said = line.partition(":")
        if said and speaker.lower() in ("assistant", "beacon", "darwin", "agent"):
            continue
        text = said if said and speaker.lower() in ("user", "caller", "patient") else line
        low = text.lower()
        for category, patterns in RED_FLAG_PATTERNS.items():
            for pat in patterns:
                m = re.search(pat, low)
                if m and not _line_is_negated(low, m.start()):
                    hits.append({"category": category, "phrase": m.group(0), "line": text.strip()})
                    break  # one hit per category per line is enough
    return hits


def has_red_flag(transcript: str) -> bool:
    return bool(scan_transcript(transcript))
