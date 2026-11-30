"""Turn what your Register kept into a card you can share: one SVG, no dependency.

From the trace your agent loop writes (RegisterAdapter(..., trace="trial/trace.jsonl")):

    python author/card.py trial/trace.jsonl -o card.svg
    python author/card.py trial/trace.jsonl --since 2026-11-23 -o week.svg   # decisions from that date on

From any Register text saved to a file, or from a published AhaBench run (no API key):

    python author/card.py --text block.txt -o card.svg
    python author/card.py --ahabench 5 -o assets/card-ahabench-seed5.svg

The card shows the Register's text at the last decision, cut to its first lines, and how many
decisions it covers. Nothing is sent anywhere. GitHub shows SVG files as they are; for X or
LinkedIn, open the SVG in a browser and take a screenshot, or convert it with any SVG tool.
"""
from __future__ import annotations

import argparse
import json
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

REPO = "github.com/SamBagetAI/agent-register"
WIDTH, LINE, CHARS = 1200, 26, 92


def from_trace(path: str | Path, since: str | None = None) -> tuple[str, int]:
    """The last Register text in an adapter trace, and the number of decisions (from `since` on)."""
    rows = [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]
    if since:
        rows = [r for r in rows if (r.get("time") or "") >= since]
    briefs = [r.get("brief") or "" for r in rows]
    text = next((b for b in reversed(briefs) if b.strip()), "")
    return text, len(rows)


def from_ahabench(seed: int) -> tuple[str, int]:
    """The Register block at the last decision of a published AhaBench run with the Register."""
    data = Path(__file__).resolve().parent.parent / "benchmarks" / "ahabench" / "data" / "logs_calls.zip"
    with zipfile.ZipFile(data) as z:
        calls = z.read(f"logbook_seed{seed}.calls.jsonl").decode().splitlines()
    rows = [json.loads(l) for l in calls]
    prompt = rows[-1]["prompt"]
    block = prompt[prompt.find("LOGBOOK ("):prompt.find("LAST TOOL RESULT")]
    # The runs were recorded when the Register was called the Logbook: drop that header line.
    block = block.split("\n", 1)[1] if block.startswith("LOGBOOK (") else block
    return block, len({r["step"] for r in rows})


def lines_for(text: str, max_lines: int) -> list[str]:
    """Top-level lines of the text, each cut to fit the card."""
    out = []
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip() or raw.startswith((" ", "\t")):
            continue
        out.append(line if len(line) <= CHARS else line[:CHARS - 3] + "...")
    return out[:max_lines]


def card(text: str, decisions: int, title: str, source: str, max_lines: int = 12) -> str:
    body = lines_for(text, max_lines)
    height = 170 + LINE * max(len(body), 1) + 70
    rows = "\n".join(
        f'<text x="48" y="{170 + i * LINE}" class="m">{escape(l)}</text>' for i, l in enumerate(body))
    sub = f"{decisions:,} decision{'' if decisions == 1 else 's'}" + (f" · {source}" if source else "")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}">
<style>
.t {{ font: 600 34px -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; fill: #f4f2ec; }}
.s {{ font: 400 20px -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; fill: #9fb3a8; }}
.m {{ font: 400 17px ui-monospace, "SF Mono", Menlo, Consolas, monospace; fill: #e6e3da; }}
.f {{ font: 400 18px ui-monospace, "SF Mono", Menlo, Consolas, monospace; fill: #1baf7a; }}
</style>
<rect width="{WIDTH}" height="{height}" rx="24" fill="#15181a"/>
<rect x="24" y="128" width="{WIDTH - 48}" height="{LINE * max(len(body), 1) + 24}" rx="12" fill="#1e2326"/>
<text x="48" y="70" class="t">{escape(title)}</text>
<text x="48" y="104" class="s">{escape(sub)}</text>
{rows}
<text x="48" y="{height - 30}" class="f">Kept by code, outside the model. {REPO}</text>
</svg>
'''


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("trace", nargs="?", help="a trace.jsonl written by RegisterAdapter(trace=...)")
    src.add_argument("--text", help="a file holding a Register's text")
    src.add_argument("--ahabench", type=int, metavar="SEED", help="a published AhaBench run (seeds 0 to 14)")
    ap.add_argument("--since", help="with a trace: keep decisions whose time is this or later (e.g. 2026-11-23)")
    ap.add_argument("--title", default="What my agent's Register kept")
    ap.add_argument("--lines", type=int, default=12, help="lines of the Register to show (default 12)")
    ap.add_argument("-o", "--out", default="register-card.svg")
    a = ap.parse_args()
    if a.ahabench is not None:
        text, n = from_ahabench(a.ahabench)
        source = f"AhaBench seed {a.ahabench}, Claude Haiku 5.5, one simulated year"
    elif a.text:
        text, n, source = Path(a.text).read_text(encoding="utf-8"), 1, ""
    else:
        text, n = from_trace(a.trace, a.since)
        source = f"since {a.since}" if a.since else ""
    if not text.strip():
        raise SystemExit("no Register text found")
    Path(a.out).write_text(card(text, n, a.title, source, a.lines), encoding="utf-8")
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
