#!/usr/bin/env python3
"""Generate index.md, citation-index.json and note-stats.json from the vault's note frontmatter."""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
VAULT = HERE.parents[1]
SECTIONS = ["Architecture", "Deep Dives", "Concepts", "Indexes", "Research"]


def frontmatter(text: str):
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---", 4)
    if end == -1:
        return {}, text
    raw = text[4:end]
    meta = {}
    for line in raw.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key, value = key.strip(), value.strip()
        if value.startswith('"'):
            try:
                meta[key] = json.loads(value)
            except json.JSONDecodeError:
                meta[key] = value.strip('"')
        elif value.startswith("[") and value.endswith("]"):
            meta[key] = [x.strip().strip('"') for x in value[1:-1].split(",") if x.strip()]
        elif value in {"true", "false"}:
            meta[key] = value == "true"
        else:
            meta[key] = value
    return meta, text[end + 5 :]


def stat(note: Path, citations: dict):
    text = note.read_text(errors="ignore")
    meta, body = frontmatter(text)
    clean = re.sub(r"```.*?```", "", body, flags=re.S)
    clean = re.sub(r"`[^`\n]*`", "", clean)
    # Keep one entry per mention, including repeated citations in a note.
    for ref in re.findall(r"\[source:([^\]]+)\]", clean):
        path, symbol = ref.rsplit("::", 1)
        symbols = citations.setdefault(path.strip(), {})
        symbols.setdefault(symbol.strip(), []).append(note.relative_to(VAULT).as_posix())
    words = len(re.findall(r"[A-Za-zА-Яа-яЁё0-9_]+", clean))
    return {
        "stem": note.stem,
        "path": note.relative_to(VAULT).as_posix(),
        "title": meta.get("title", note.stem),
        "type": meta.get("type", ""),
        "summary": meta.get("summary", ""),
        "words": words,
        "diagrams": len(re.findall(r"```mermaid\b", body)),
        "citations": len(re.findall(r"\[source:[^\]]+\]", clean)),
        "wikilinks": len(re.findall(r"\[\[[^\]]+\]\]", clean)),
    }


def main():
    rows = []
    citations = {}
    for section in SECTIONS:
        for note in sorted((VAULT / section).glob("*.md")):
            rows.append(stat(note, citations))
    (HERE / "citation-index.json").write_text(
        json.dumps(citations, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    (HERE / "note-stats.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n")

    lines = [
        "---",
        'title: "index"',
        'aliases: ["Индекс Rattle", "Rattle index"]',
        "tags: [rattle, index, meta]",
        "type: index",
        'source: "reference_Language/rattle-main"',
        'version: "research preview (snapshot 2026-12-17)"',
        f"created: {date.today().isoformat()}",
        'summary: "Сгенерированный индекс всех заметок Language/rattle с числом слов, Mermaid-диаграмм, цитат и ссылок."',
        "---",
        "",
        "# index",
        "",
        f"Сгенерировано `build_index.py` по frontmatter. Заметок: {len(rows)}; "
        f"Mermaid-диаграмм: {sum(r['diagrams'] for r in rows)}; "
        f"цитат `source`: {sum(r['citations'] for r in rows)}; "
        f"wikilinks: {sum(r['wikilinks'] for r in rows)}.",
        "",
        "Начни с [[Home]] и [[Rattle HLD]]. Машинные числа лежат в "
        "`.workflow/rattle-architecture/code-index.json`; происхождение и границы — в "
        "[[Method and Evidence]].",
        "",
    ]
    for section in SECTIONS:
        rs = [r for r in rows if r["path"].startswith(section + "/")]
        lines += [f"## {section} ({len(rs)})", "",
                  "| Заметка | Тип | Слов | Диагр. | Цитат | О чём |",
                  "|---|---|---:|---:|---:|---|"]
        for r in rs:
            summary = r["summary"].replace("|", "\\|")
            lines.append(
                f"| [[{r['stem']}]] | {r['type']} | {r['words']} | "
                f"{r['diagrams']} | {r['citations']} | {summary} |"
            )
        lines.append("")
    lines += ["## Связи", "", "- [[Home]] — карта контента и точка входа.",
              "- [[Method and Evidence]] — как получены числа и что не проверялось.",
              "- [[Log]] — хронология.", ""]
    (VAULT / "index.md").write_text("\n".join(lines))
    print(json.dumps({"notes": len(rows), "diagrams": sum(r["diagrams"] for r in rows),
                      "citations": sum(r["citations"] for r in rows),
                      "wikilinks": sum(r["wikilinks"] for r in rows)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
