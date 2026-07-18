"""Assemble docs/research/bibliography.md from the research workflow journal."""
import json
import pathlib

JOURNAL = ("/home/deploy/.claude/projects/-home-deploy-ai-exchange-healthcare/"
           "cb2bb08b-2106-418e-9ca5-e211ef8b17f3/subagents/workflows/wf_586e3d48-ffd/journal.jsonl")

papers, seen = [], set()
for line in pathlib.Path(JOURNAL).read_text().splitlines():
    try:
        rec = json.loads(line)
    except Exception:
        continue
    if rec.get("type") != "result":
        continue
    val = rec.get("value") or rec.get("result") or {}
    if isinstance(val, str):
        try:
            val = json.loads(val)
        except Exception:
            continue
    for p in val.get("papers", []) if isinstance(val, dict) else []:
        key = (p.get("short", "").lower().replace(" ", "")[:40], p.get("year"))
        if key in seen or not p.get("short"):
            continue
        seen.add(key)
        papers.append(p)

# group by relevance bucket (first token like R1..R8 or a keyword)
def bucket(p):
    rel = (p.get("relevance") or "").upper()
    for r in ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "R9"]:
        if r in rel:
            return r
    return "OTHER / model-target / validation / why-now"

RULE_TITLES = {
    "R1": "R1 — Illness onset (respiratory rate, RHR, HRV)",
    "R2": "R2 — Cardio drift (resting-HR trajectory)",
    "R3": "R3 — Mobility / frailty (gait speed)",
    "R4": "R4 — Recovery / burnout (HRV)",
    "R5": "R5 — Sleep regularity",
    "R6": "R6 — Women's health (cycle / temperature)",
    "R7": "R7 — Fall risk (gait quality)",
    "R8": "R8 — Adherence / engagement",
    "R9": "R9 — Red-flag safety",
    "OTHER / model-target / validation / why-now": "Model targets · wearable validation · LLM-health · digital biomarkers",
}

groups = {}
for p in papers:
    groups.setdefault(bucket(p), []).append(p)

out = ["# Darwin — Research Bibliography",
       "",
       f"**{len(papers)} verified papers** grounding Darwin's prediction rules, model targets, and pitch. "
       "Gathered and existence-checked by a 12-domain research workflow (17–18 July 2026). "
       "Per-domain detail lives in `docs/research/papers/*.md`. Each entry: citation · finding (plain English) · "
       "key numbers · what it supports.",
       ""]
order = ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "R9",
         "OTHER / model-target / validation / why-now"]
for g in order:
    items = groups.get(g)
    if not items:
        continue
    out.append(f"## {RULE_TITLES.get(g, g)}  ({len(items)})")
    out.append("")
    for p in sorted(items, key=lambda x: x.get("year", 0)):
        url = p.get("doi_or_url", "")
        out.append(f"- **{p.get('short')}** — {p.get('finding_plain','')}  ")
        out.append(f"  _{p.get('quantitative','')}_  ")
        out.append(f"  Supports: {p.get('relevance','')} · [{url}]({url})")
    out.append("")

pathlib.Path("docs/research/bibliography.md").write_text("\n".join(out))
print(f"wrote docs/research/bibliography.md — {len(papers)} papers across {len(groups)} groups")
for g in order:
    if groups.get(g):
        print(f"  {g}: {len(groups[g])}")
