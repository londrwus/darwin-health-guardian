"""Streaming Apple Health export parser.

Handles: export.zip or bare export.xml, the malformed-DTD preamble in real
exports (skip everything before <HealthData), lxml iterparse with element
clearing (exports are 100MB-1GB), canonical metric mapping, batch upserts
with source-priority dedup.
"""
import io
import os
import zipfile
from collections import Counter
from collections.abc import Callable
from datetime import date, datetime

from lxml import etree

from app.ingest.normalize import (
    ALL_APPLE_TYPES,
    APPLE_CATEGORY_TYPES,
    APPLE_QUANTITY_MAP,
    SLEEP_STAGE_CODES,
    source_priority,
)
from app.ingest.store import BatchWriter
from app.logging_setup import log

_PREAMBLE_SCAN = 4 * 1024 * 1024  # <HealthData appears within the first few MB


def _open_export_xml(path: str) -> io.BufferedReader | io.BufferedIOBase:
    """Open export.xml from a zip or bare xml path, positioned AFTER the DTD preamble."""
    if zipfile.is_zipfile(path):
        zf = zipfile.ZipFile(path)
        name = next((n for n in zf.namelist() if n.endswith("export.xml") and "cda" not in n), None)
        if name is None:
            raise ValueError("No export.xml found in the zip file.")
        f: io.BufferedIOBase = zf.open(name)
    else:
        f = open(path, "rb")
    head = f.read(_PREAMBLE_SCAN)
    idx = head.find(b"<HealthData")
    if idx == -1:
        raise ValueError("File doesn't look like an Apple Health export (no <HealthData>).")
    body = io.BytesIO(b'<?xml version="1.0" encoding="UTF-8"?>\n' + head[idx:])
    return _ChainedStream(body, f)


class _ChainedStream(io.RawIOBase):
    def __init__(self, first: io.BytesIO, rest: io.BufferedIOBase):
        self.first, self.rest = first, rest

    def readable(self) -> bool:
        return True

    def read(self, n: int = -1) -> bytes:
        chunk = self.first.read(n)
        if chunk:
            return chunk
        return self.rest.read(n)


def _parse_dt(s: str) -> datetime:
    # "2024-01-01 12:00:00 +0000"
    try:
        return datetime.fromisoformat(s)
    except ValueError:
        return datetime.strptime(s, "%Y-%m-%d %H:%M:%S %z")


def parse_apple_export(
    path: str,
    user_id: int,
    writer: BatchWriter,
    progress: Callable[[dict], None] | None = None,
    provider: str = "apple",
    me_out: dict | None = None,
) -> dict:
    """Stream-parse export, write canonical samples via writer. Returns per-metric counts.
    If me_out is given, demographics from the <Me> element (sex, dob) are stored into it."""
    counts: Counter[str] = Counter()
    seen = 0
    size = os.path.getsize(path)
    stream = _open_export_xml(path)
    context = etree.iterparse(stream, events=("end",), tag=("Record", "Me"), recover=True, huge_tree=True)
    for _, elem in context:
        if elem.tag == "Me":
            if me_out is not None:
                hk_sex = elem.get("HKCharacteristicTypeIdentifierBiologicalSex") or ""
                if hk_sex.endswith("Female"):
                    me_out["sex"] = "F"
                elif hk_sex.endswith("Male"):
                    me_out["sex"] = "M"
                dob_s = elem.get("HKCharacteristicTypeIdentifierDateOfBirth") or ""
                try:
                    me_out["dob"] = date.fromisoformat(dob_s)
                except ValueError:
                    pass
            elem.clear()
            continue
        seen += 1
        rtype = elem.get("type")
        if rtype in ALL_APPLE_TYPES:
            try:
                start = _parse_dt(elem.get("startDate"))
                end = _parse_dt(elem.get("endDate"))
                source = elem.get("sourceName") or ""
                q = source_priority(source, provider)
                if rtype in APPLE_QUANTITY_MAP:
                    metric, conv, unit = APPLE_QUANTITY_MAP[rtype]
                    value = conv(float(elem.get("value")), elem.get("unit") or "")
                else:
                    metric = APPLE_CATEGORY_TYPES[rtype]
                    if metric == "sleep_stage":
                        code = SLEEP_STAGE_CODES.get(elem.get("value") or "")
                        if code is None:
                            elem.clear()
                            continue
                        value, unit = float(code), "stage"
                    elif metric == "mindful_minutes":
                        value, unit = (end - start).total_seconds() / 60.0, "min"
                    else:  # irregular_rhythm event
                        value, unit = 1.0, "event"
                writer.add(user_id, metric, start, end, value, unit, source, provider, q)
                counts[metric] += 1
            except (TypeError, ValueError):
                pass  # skip malformed records, keep streaming
        if seen % 50000 == 0:
            elem.clear()
            while elem.getprevious() is not None:
                del elem.getparent()[0]
            if progress:
                progress({"stage": "parse", "records_seen": seen, "counts": dict(counts)})
        else:
            elem.clear()
            while elem.getprevious() is not None:
                del elem.getparent()[0]
    writer.flush()
    log.info("apple_export_parsed", user_id=user_id, records_seen=seen,
             kept=sum(counts.values()), size_mb=round(size / 1e6, 1), counts=dict(counts))
    return dict(counts)
