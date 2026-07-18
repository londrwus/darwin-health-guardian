"""Repro: run the Apple export parser on a real export.zip with a stub writer."""
import sys
import time

sys.path.insert(0, ".")

# Stub the DB-backed store module so the parser imports without psycopg/postgres.
import types

stub = types.ModuleType("app.ingest.store")
stub.BatchWriter = object
sys.modules["app.ingest.store"] = stub

from app.ingest.apple_export import parse_apple_export


class StubWriter:
    def __init__(self):
        self.n = 0

    def add(self, *a, **k):
        self.n += 1

    def flush(self):
        pass


def progress(p):
    print(f"progress: seen={p['records_seen']} kept={sum(p['counts'].values())}", flush=True)


t0 = time.time()
counts = parse_apple_export(sys.argv[1], user_id=999, writer=StubWriter(), progress=progress)
print(f"DONE in {time.time() - t0:.1f}s, counts={counts}")
