#!/usr/bin/env python3
"""Validate the Language/rattle second-brain vault.

Checks: frontmatter, duplicate stems, wikilinks, source citations,
Feynman explanations after every Mermaid block, optional manifest and
optional real Mermaid rendering through mmdc.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
VAULT = HERE.parents[1]
SOURCE_DEFAULT = VAULT.parents[1] / "reference_Language" / "rattle-main"

REQUIRED = {"title", "aliases", "tags", "type", "source", "version", "created", "summary"}
WEIGHT = ["Что происходит", "Почему так", "Аналогия", "Привязка к коду"]
CITATION_RE = re.compile(r"\[source:([^\]]+)\]")
WIKILINK_RE = re.compile(r"!?\[\[([^\]]+)\]\]")


def read_meta(text: str):
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---", 4)
    if end == -1:
        return None, text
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
        else:
            meta[key] = value
    return meta, text[end + 5 :]


def blank_fences(text: str):
    """Return text with fenced blocks blanked and a list of (lang, body)."""
    lines = text.splitlines()
    out = list(lines)
    blocks = []
    i = 0
    while i < len(lines):
        m = re.match(r"^\s*```(\S*)\s*$", lines[i])
        if not m:
            i += 1
            continue
        lang = m.group(1).lower()
        j = i + 1
        while j < len(lines) and not re.match(r"^\s*```\s*$", lines[j]):
            j += 1
        if j >= len(lines):
            blocks.append((lang, "\n".join(lines[i + 1 :])))
            for k in range(i, len(lines)):
                out[k] = ""
            break
        body = "\n".join(lines[i + 1 : j])
        blocks.append((lang, body))
        for k in range(i, j + 1):
            out[k] = ""
        i = j + 1
    return "\n".join(out), blocks


def explanation_after(lines, close_line):
    i = close_line + 1
    while i < len(lines) and not lines[i].strip():
        i += 1
    if i >= len(lines) or not lines[i].lstrip().startswith(">"):
        return None
    parts = []
    while i < len(lines) and lines[i].lstrip().startswith(">"):
        s = lines[i].lstrip()[1:]
        if s.startswith(" "):
            s = s[1:]
        parts.append(s)
        i += 1
    return "\n".join(parts).strip()


def hash_file(path: Path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(4 * 1024 * 1024)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault", default=str(VAULT))
    ap.add_argument("--source", default=str(SOURCE_DEFAULT))
    ap.add_argument("--manifest", default=str(HERE / "source-manifest.sha256"))
    ap.add_argument("--mmdc", default=None)
    ap.add_argument("--chrome", default="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    ap.add_argument("--check-manifest", action="store_true")
    ap.add_argument("--out", default=str(HERE / "validation-report.json"))
    args = ap.parse_args()

    vault = Path(args.vault).resolve()
    source = Path(args.source).resolve()
    errors, warnings = [], []
    notes = sorted(p for p in vault.rglob("*.md") if ".workflow" not in p.parts)
    stems = {}
    total = {"notes": len(notes), "diagrams": 0, "citations": 0, "wikilinks": 0}

    # First pass: metadata and duplicate stems.
    parsed = {}
    for p in notes:
        text = p.read_text(errors="ignore")
        meta, body = read_meta(text)
        parsed[p] = (text, meta, body)
        if p.stem in stems:
            errors.append(f"duplicate note stem {p.stem}: {stems[p.stem]} and {p}")
        stems[p.stem] = p.relative_to(vault).as_posix()
        if not meta:
            errors.append(f"{p.relative_to(vault)}: missing frontmatter")
            continue
        for key in REQUIRED:
            if key not in meta:
                errors.append(f"{p.relative_to(vault)}: missing frontmatter field {key}")
        if meta.get("title") != p.stem:
            errors.append(f"{p.relative_to(vault)}: title {meta.get('title')!r} != stem {p.stem!r}")

    # Second pass: links, citations, explanations.
    for p, (text, meta, body) in parsed.items():
        rel = p.relative_to(vault).as_posix()
        outside, blocks = blank_fences(body)
        if sum(1 for _ in re.finditer(r"(?m)^\s*```", body)) % 2:
            errors.append(f"{rel}: odd number of code fences")
        # Inline code is documentation, not live links/citations (matching the
        # vault contract: citations inside backticks do not count).
        live = re.sub(r"`[^`\n]*`", "", outside)
        for target in WIKILINK_RE.findall(live):
            if "\n" in target:
                errors.append(f"{rel}: newline inside wikilink {target!r}")
                continue
            target = target.split("|", 1)[0].split("#", 1)[0].strip()
            if target and target not in stems:
                errors.append(f"{rel}: unresolved wikilink [[{target}]]")
            total["wikilinks"] += 1
        for citation in CITATION_RE.findall(live):
            total["citations"] += 1
            if "::" not in citation:
                errors.append(f"{rel}: citation lacks :: {citation!r}")
                continue
            path, symbol = citation.rsplit("::", 1)
            f = source / path.strip()
            if not f.is_file():
                errors.append(f"{rel}: citation path missing {path!r}")
            elif symbol.strip() not in f.read_text(errors="ignore"):
                errors.append(f"{rel}: symbol {symbol!r} not found in {path}")

        # Mermaid blocks and the explanation immediately following each.
        lines = body.splitlines()
        i = 0
        while i < len(lines):
            if re.match(r"^\s*```mermaid\s*$", lines[i]):
                close = i + 1
                while close < len(lines) and not re.match(r"^\s*```\s*$", lines[close]):
                    close += 1
                if close >= len(lines):
                    errors.append(f"{rel}: unterminated mermaid block at line {i + 1}")
                    break
                total["diagrams"] += 1
                exp = explanation_after(lines, close)
                if exp is None:
                    errors.append(f"{rel}: no blockquote explanation immediately after diagram at line {i + 1}")
                else:
                    norm = re.sub(r"\s+", " ", exp)
                    for word in WEIGHT:
                        if word not in norm:
                            errors.append(f"{rel}: explanation after line {i + 1} lacks {word!r}")
                    stripped = re.sub(r"[^A-Za-zА-Яа-яЁё0-9]", "", norm)
                    if len(stripped) < 400:
                        errors.append(f"{rel}: explanation after line {i + 1} is only {len(stripped)} letters")
                    if exp.count("Аналогия") != 1:
                        warnings.append(f"{rel}: explanation has {exp.count('Аналогия')} analogies")
                i = close + 1
            else:
                i += 1

    # Manifest check.
    manifest_result = {"checked": False}
    if args.check_manifest:
        manifest_result = {"checked": True, "errors": 0, "entries": 0, "missing": [], "extra": []}
        mpath = Path(args.manifest)
        wanted = {}
        for line in mpath.read_text().splitlines():
            if not line:
                continue
            if len(line) < 67 or line[64:66] != "  ":
                errors.append(f"manifest: malformed line {line[:80]!r}")
                continue
            wanted[line[66:]] = line[:64]
        manifest_result["entries"] = len(wanted)
        present = []
        for cur, dnames, fnames in os.walk(source):
            for fn in fnames:
                if fn == ".DS_Store":
                    continue
                full = Path(cur) / fn
                present.append(full.relative_to(source).as_posix())
        manifest_result["extra"] = sorted(set(present) - set(wanted))[:20]
        manifest_result["missing"] = sorted(set(wanted) - set(present))[:20]
        manifest_result["errors"] += len(manifest_result["extra"]) + len(manifest_result["missing"])
        for rel, expected in wanted.items():
            full = source / rel
            if not full.exists():
                continue
            if full.is_symlink():
                got = hashlib.sha256(os.readlink(full).encode()).hexdigest()
            else:
                got = hash_file(full)
            if got != expected:
                manifest_result["errors"] += 1
                if manifest_result["errors"] <= 20:
                    errors.append(f"manifest mismatch: {rel}")
        if manifest_result["errors"]:
            errors.append(f"manifest errors: {manifest_result['errors']}")

    # Mermaid rendering.
    render = {"attempted": False, "ok": 0, "failed": 0, "examples": []}
    if args.mmdc:
        render["attempted"] = True
        mmdc = args.mmdc
        with tempfile.TemporaryDirectory(prefix="rattle-mmd-") as td:
            td = Path(td)
            cfg = td / "puppeteer.json"
            cfg.write_text(json.dumps({"executablePath": args.chrome,
                                       "args": ["--no-sandbox", "--disable-setuid-sandbox"]}))
            n = 0
            for p, (text, meta, body) in parsed.items():
                rel = p.relative_to(vault).as_posix()
                _, blocks = blank_fences(body)
                for lang, mm in blocks:
                    if lang != "mermaid":
                        continue
                    n += 1
                    in_file = td / f"d{n}.mmd"
                    out_file = td / f"d{n}.svg"
                    in_file.write_text(mm)
                    try:
                        cp = subprocess.run(
                            [mmdc, "-i", str(in_file), "-o", str(out_file), "-p", str(cfg)],
                            capture_output=True, text=True, timeout=90,
                        )
                    except subprocess.TimeoutExpired:
                        render["failed"] += 1
                        errors.append(f"{rel}: mermaid render timeout #{n}")
                        continue
                    if cp.returncode != 0 or not out_file.exists():
                        render["failed"] += 1
                        err = (cp.stderr or cp.stdout or "").strip().splitlines()[-3:]
                        render["examples"].append(" | ".join(err))
                        errors.append(f"{rel}: mermaid render failed #{n}: {' | '.join(err)[:300]}")
                    else:
                        render["ok"] += 1

    report = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "totals": total,
        "errors": errors,
        "warnings": warnings,
        "manifest": manifest_result,
        "mermaid_render": render,
    }
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"totals": total, "errors": len(errors), "warnings": len(warnings),
                      "manifest": manifest_result, "mermaid_render": render},
                     ensure_ascii=False))
    if errors:
        for e in errors[:40]:
            print("ERROR:", e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
