"""Builds the walkthrough page from the template, the script and the model's data.

    walkthrough/index.html     complete, self-contained page; open it straight from disk
    walkthrough/artifact.html  the same page without the outer document tags, for publishing

Two checks run on every build and stop it if they fail:
  * every line-by-line explanation still matches a line of the real code it describes;
  * every glossary term is marked (and so has a definition one tap away) the first
    time it appears in the reading order.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent

# words or phrases that count as "using" each glossary term
PHRASES = {
    "mach": ["mach number"], "face": ["engine face"], "boom": ["sonic boom"], "decibel": ["decibel"], "breakeven": ["break-even"], "bypass": ["bypass engine"], "core": ["core"], "turbojet": ["turbojet"], "ramjet": ["ramjet"],
    "afterburner": ["afterburner"], "twin": ["digital twin"], "thrust": ["thrust"], "kn": ["kilonewton"],
    "isp": ["specific impulse"], "pressure": ["pressure"], "density": ["density"], "drag": ["drag"],
    "shock": ["shock wave"], "recovery": ["pressure recovery"], "shaft": ["shaft"], "pr": ["pressure ratio"],
    "surge": ["surge"], "efficiency": ["efficiency"], "enthalpy": ["enthalpy"], "throat": ["throat"],
    "throttle": ["throttle"], "heatsink": ["heat sink"], "sensor": ["sensor"], "noise": ["noise"],
    "health": ["health parameter"], "kalman": ["kalman filter"], "margin": ["margin"], "ld": ["lift-to-drag"],
}


def check_terms(template: str) -> list:
    body = template[template.index('<article id="chapters">'):template.index("</article>")]
    body = re.sub(r'<span class="term" data-term="(\w+)">(.*?)</span>', lambda m: f"⟦{m.group(1)}:{m.group(2)}⟧", body)
    text = re.sub(r"<[^>]+>", " ", body).lower()
    problems = []
    for key, phrases in PHRASES.items():
        hits = [text.find(p) for p in phrases if text.find(p) >= 0]
        if not hits:
            problems.append(f"glossary term '{key}' is never used in the chapters")
            continue
        first = min(hits)
        open_at = text.rfind("⟦", 0, first + 1)
        close_at = text.rfind("⟧", 0, first + 1)
        if not (open_at > close_at and text.startswith(f"⟦{key}:", open_at)):
            problems.append(f"'{key}' is used before it is defined: ...{text[max(0, first - 60):first + 40].strip()}...")
    return problems


def check_explanations(script: str, snippets: dict) -> list:
    problems = []
    block = script[script.index("const EXPLAIN = {"):script.index("function esc(")]
    for name, body in re.findall(r"^  (\w+): \[(.*?)\]\],?$", block, flags=re.S | re.M):
        if name not in snippets:
            problems.append(f"explanations exist for unknown snippet '{name}'")
            continue
        code = snippets[name]["code"]
        for match in re.findall(r"\[\s*'((?:[^'\\]|\\.)*)',", body):
            if match.replace("\\'", "'") not in code:
                problems.append(f"explanation for '{name}' no longer matches the code: {match}")
        n_lines = len([ln for ln in code.splitlines() if ln.strip()])
        if not (4 if name == "plan" else 10) <= n_lines <= 20:
            problems.append(f"snippet '{name}' has {n_lines} lines; the tutorial wants 10 to 20")
    for name in snippets:
        if f"\n  {name}: [" not in block:
            problems.append(f"snippet '{name}' has no line-by-line explanations")
    return problems


def build(data: dict) -> Path:
    template = (HERE / "template.html").read_text()
    script = (HERE / "app.js").read_text()
    marker = "/* ---------- navigation ---------- */"
    script = script.replace(marker, (HERE / "app2.js").read_text() + "\n" + marker)
    problems = check_terms(template) + check_explanations(script, data["snippets"])
    if problems:
        raise SystemExit("walkthrough build failed:\n  - " + "\n  - ".join(problems))
    payload = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    page = template.replace("/*__DATA__*/", payload).replace("/*__SCRIPT__*/", script)
    (HERE / "artifact.html").write_text(page)
    head_end = page.index("<style>")
    full = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            + page[:head_end] + page[head_end:page.index("</style>") + 8]
            + "\n<style>body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>\n</head>\n<body>\n"
            + page[page.index("</style>") + 8:] + "\n</body>\n</html>\n")
    out = HERE / "index.html"
    out.write_text(full)
    return out


if __name__ == "__main__":
    data = json.loads((HERE.parent / "outputs" / "data" / "walkthrough_data.json").read_text())
    print(build(data))
