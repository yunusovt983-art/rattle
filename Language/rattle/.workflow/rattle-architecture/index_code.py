#!/usr/bin/env python3
"""Deterministic inventory of the rattle-main snapshot.

Reads the immutable source tree, writes JSON indexes and a SHA-256 manifest
next to this script. It does not build or run anything from the snapshot.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import tomllib
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
VAULT = HERE.parents[1]
DEFAULT_SOURCE = VAULT.parents[1] / "reference_Language" / "rattle-main"

CODE_EXT = {
    ".antt", ".rt", ".rs", ".lean", ".py", ".sh", ".bazel", ".bzl",
    ".c", ".h", ".agda", ".s", ".java", ".js", ".ts", ".bats",
}
TEXT_EXT = CODE_EXT | {
    ".md", ".toml", ".json", ".jsonl", ".txt", ".tsv", ".nf", ".dump",
    ".status", ".stdout", ".stderr", ".stdin", ".yml", ".yaml", ".cfg",
    ".html", ".css", ".agda-lib", ".lock",
}
HASH_CHUNK = 4 * 1024 * 1024


def classify(path: Path):
    """Return (group, bucket) for a path relative to the snapshot root."""
    s = path.as_posix()
    if s.startswith("antt/mathlib/"):
        bucket = "anTT Mathlib translation"
    elif s.startswith("antt/fixtures/"):
        bucket = "AnTT fixtures"
    elif "/third_party/" in s:
        bucket = "third_party / ported"
    elif s.startswith("antt/port/"):
        bucket = "AnTT ports (first-party adapted)"
    elif s.startswith("rattle/logic/generated/"):
        bucket = "Rattle generated logic"
    elif s.startswith("rattle/compiler/antt/accepted/"):
        bucket = "Rattle accepted AnTT fixtures"
    else:
        bucket = "first-party and tests"

    if s.startswith("rattle/"):
        parts = path.parts
        sub = parts[1] if len(parts) > 1 else ""
        group = f"rattle/{sub}" if sub and (len(parts) > 2 or sub in {"README.md", "RELATED_WORK.md"}) else "rattle"
    elif s.startswith("antt/"):
        parts = path.parts
        sub = parts[1] if len(parts) > 1 else ""
        group = f"antt/{sub}" if sub and (len(parts) > 2 or sub in {"README.md", "NOTICE.md"}) else "antt"
    elif s.startswith("x86-model/"):
        parts = path.parts
        sub = parts[1] if len(parts) > 1 else ""
        group = f"x86-model/{sub}" if sub and (len(parts) > 2 or sub in {"README.md"}) else "x86-model"
    elif s.startswith("skills/"):
        group = "skills"
    elif s == "README.md" or s in {"AGENTS.md", "CLAUDE.md", "LICENSE", "NOTICE"}:
        group = "root"
    else:
        group = s.split("/", 1)[0] or "root"
    return group, bucket


def read_and_measure(path: Path):
    """Return (size, sha256, physical_lines, nonblank_lines) for a regular file."""
    h = hashlib.sha256()
    size = 0
    newlines = 0
    last = b""
    try:
        with open(path, "rb") as fh:
            while True:
                chunk = fh.read(HASH_CHUNK)
                if not chunk:
                    break
                h.update(chunk)
                size += len(chunk)
                newlines += chunk.count(b"\n")
                last = chunk[-1:]
    except OSError as exc:
        return {"error": str(exc)}
    ext = path.suffix.lower()
    lines = newlines + (1 if size and last != b"\n" else 0) if ext in TEXT_EXT else 0
    return size, h.hexdigest(), lines


def stat_entry(rel: Path, full: Path):
    st = full.lstat()
    if full.is_symlink():
        target = os.readlink(full)
        return {
            "path": rel.as_posix(), "kind": "symlink", "bytes": st.st_size,
            "sha256": hashlib.sha256(target.encode()).hexdigest(), "target": target,
        }
    size, digest, text_lines = read_and_measure(full)
    return {
        "path": rel.as_posix(), "kind": "file", "bytes": size,
        "sha256": digest, "text_lines": text_lines,
    }


def add_ext(bucket: dict, ext: str, entry: dict):
    d = bucket.setdefault(ext or "(none)", {"files": 0, "bytes": 0, "text_lines": 0})
    d["files"] += 1
    d["bytes"] += entry["bytes"]
    d["text_lines"] += entry.get("text_lines", 0)


def module_dirs(base: Path, min_depth=1, max_depth=2):
    out = []
    if not base.exists():
        return out
    for p in sorted(base.iterdir()):
        if not p.is_dir():
            continue
        rows = [f for f in p.rglob("*") if f.is_file() and f.name != ".DS_Store"]
        if not rows:
            continue
        ext = Counter(f.suffix.lower() for f in rows)
        lines = 0
        for f in rows:
            if f.suffix.lower() in CODE_EXT and not f.is_symlink():
                with open(f, "rb") as fh:
                    lines += fh.read().count(b"\n")
        out.append({"name": p.name, "path": p.relative_to(SOURCE).as_posix(),
                    "files": len(rows), "code_lines": lines,
                    "rt": ext.get(".rt", 0), "antt": ext.get(".antt", 0),
                    "rs": ext.get(".rs", 0), "lean": ext.get(".lean", 0)})
    return sorted(out, key=lambda x: x["name"])


def crate_index():
    root = SOURCE / "antt" / "Cargo.toml"
    # All workspace packages and the three path-dependency crates below
    # kernels/proved (kernel, store, wide).  mathlib/tools has independent
    # manifests and is not part of the AnTT build.
    members = sorted(
        p.parent for p in (SOURCE / "antt").rglob("Cargo.toml")
        if "mathlib" not in p.parts and p.parent != SOURCE / "antt"
    )
    pkgs = {}
    for p in members:
        d = tomllib.loads((p / "Cargo.toml").read_text())
        name = d["package"]["name"]
        lib_rs = p / "src" / "lib.rs"
        doc = ""
        if lib_rs.exists():
            for line in lib_rs.read_text(errors="ignore").splitlines():
                if line.startswith("//!"):
                    t = line[3:].strip()
                    if t:
                        doc = t
                        break
                elif doc:
                    break
        rs_files = [x for x in p.rglob("*.rs") if x.is_file() and x.name != ".DS_Store"]
        rs_lines = sum(x.read_bytes().count(b"\n") for x in rs_files)
        deps = sorted(
            k for k in d.get("dependencies", {})
            if k.startswith("antt") or k == "agda2antt"
        )
        dev = sorted(
            k for k in d.get("dev-dependencies", {})
            if k.startswith("antt") or k == "agda2antt"
        )
        pkgs[name] = {
            "name": name, "path": p.relative_to(SOURCE).as_posix(),
            "description": doc, "rust_files": len(rs_files), "rust_lines": rs_lines,
            "dependencies": deps, "dev_dependencies": dev,
        }
    edges = []
    for name, p in pkgs.items():
        for dep in p["dependencies"]:
            if dep in pkgs:
                edges.append({"from": name, "to": dep})
    return {
        "workspace": "antt/Cargo.toml",
        "packages": len(pkgs),
        "crates": [pkgs[k] for k in sorted(pkgs)],
        "dependency_edges": sorted(edges, key=lambda e: (e["from"], e["to"])),
        "dependency_edge_count": len(edges),
    }


def test_index(files):
    out = {}
    rattle = [f for f in files if f["path"].startswith("rattle/") and f["kind"] == "file"]
    antt = [f for f in files if f["path"].startswith("antt/") and f["kind"] == "file"]
    out["rattle_test_attributes"] = 0
    out["rattle_test_files"] = 0
    for f in rattle:
        if f["path"].endswith(".rt"):
            t = (SOURCE / f["path"]).read_text(errors="ignore")
            n = len(re.findall(r"(?m)^\s*#\[test\]", t))
            if n:
                out["rattle_test_attributes"] += n
                out["rattle_test_files"] += 1
    out["rattle_build_files_with_test_macro"] = 0
    for f in rattle:
        if f["path"].endswith("BUILD.bazel"):
            t = (SOURCE / f["path"]).read_text(errors="ignore")
            if re.search(r"\b(theorem_test|rattle_test|sh_test|test_suite|proved_test)\s*\(", t):
                out["rattle_build_files_with_test_macro"] += 1
    expect = Counter()
    expect_files = set()
    for f in antt:
        if f["path"].startswith("antt/fixtures/") and f["path"].endswith(".antt"):
            t = (SOURCE / f["path"]).read_text(errors="ignore")
            for m in re.finditer(r"(?m)^-- expect:\s*(.*)$", t):
                line = m.group(1).strip()
                expect_files.add(f["path"])
                if line.startswith("accept"):
                    expect["accept"] += 1
                elif line.startswith("reject"):
                    expect["reject"] += 1
                else:
                    expect["other"] += 1
    out["antt_expect_files"] = len(expect_files)
    out["antt_expect"] = dict(expect)
    out["antt_expect_total"] = sum(expect.values())
    out["antt_accept_dirs"] = len([p for p in (SOURCE / "antt/fixtures/accept").iterdir() if p.is_dir()])
    out["antt_reject_dirs"] = len([p for p in (SOURCE / "antt/fixtures/reject").iterdir() if p.is_dir()])
    out["rattle_examples"] = sorted(
        p.name for p in (SOURCE / "rattle/examples").iterdir() if p.is_dir()
    )
    out["rattle_tests_top"] = len([p for p in (SOURCE / "rattle/tests").iterdir() if p.is_dir()])
    macros = {}
    for name in ("rattle_library", "rattle_binary", "rattle_test", "theorem_test",
                 "rattle_logic", "sh_test"):
        macros[name] = 0
    for f in rattle:
        if Path(f["path"]).name == "BUILD.bazel":
            t = (SOURCE / f["path"]).read_text(errors="ignore")
            for name in macros:
                macros[name] += len(re.findall(r"(?<![A-Za-z0-9_])" + name + r"\s*\(", t))
    out["rattle_build_files"] = sum(1 for f in rattle if Path(f["path"]).name == "BUILD.bazel")
    out["rattle_build_macro_occurrences"] = macros
    return out


def main():
    global SOURCE
    SOURCE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_SOURCE
    if not SOURCE.exists():
        raise SystemExit(f"source not found: {SOURCE}")
    files = []
    dirs = 0
    for cur, dnames, fnames in os.walk(SOURCE):
        dnames[:] = [d for d in dnames if d != ".git"]
        dirs += len(dnames)
        for fn in fnames:
            if fn == ".DS_Store":
                continue
            full = Path(cur) / fn
            rel = full.relative_to(SOURCE)
            files.append(stat_entry(rel, full))
    files.sort(key=lambda x: x["path"])
    regular = [f for f in files if f["kind"] == "file"]
    links = [f for f in files if f["kind"] == "symlink"]

    by_top = defaultdict(lambda: {"files": 0, "regular_files": 0, "symlinks": 0,
                                  "bytes": 0, "text_lines": 0, "code_lines": 0,
                                  "extensions": {}})
    groups = defaultdict(lambda: {"files": 0, "bytes": 0, "text_lines": 0,
                                  "code_lines": 0, "extensions": {}})
    buckets = defaultdict(lambda: {"files": 0, "bytes": 0, "text_lines": 0,
                                   "code_lines": 0})
    ext_all = defaultdict(lambda: {"files": 0, "bytes": 0, "text_lines": 0})

    for f in files:
        ext = Path(f["path"]).suffix.lower() or "(none)"
        top = f["path"].split("/", 1)[0]
        g, b = classify(Path(f["path"]))
        is_symlink = f["kind"] == "symlink"
        for container in (by_top[top], groups[g]):
            container["files"] += 1
            container["bytes"] += f.get("bytes", 0)
            container["text_lines"] += f.get("text_lines", 0)
            if ext in CODE_EXT:
                container["code_lines"] += f.get("text_lines", 0)
            add_ext(container["extensions"], ext, f)
        by_top[top]["regular_files" if not is_symlink else "symlinks"] += 1
        buckets[b]["files"] += 1
        buckets[b]["bytes"] += f.get("bytes", 0)
        buckets[b]["text_lines"] += f.get("text_lines", 0)
        if ext in CODE_EXT:
            buckets[b]["code_lines"] += f.get("text_lines", 0)
        ext_all[ext]["files"] += 1
        ext_all[ext]["bytes"] += f.get("bytes", 0)
        ext_all[ext]["text_lines"] += f.get("text_lines", 0)

    summary = {
        "schema": 1,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": str(SOURCE),
        "snapshot": "reference_Language/rattle-main (no .git metadata; file mtime 2026-12-17)",
        "policy": "all regular files except .DS_Store; symlinks recorded, never followed",
        "counts": {
            "files": len(files), "regular_files": len(regular), "symlinks": len(links),
            "directories": dirs, "bytes": sum(f.get("bytes", 0) for f in files),
            "text_lines": sum(f.get("text_lines", 0) for f in regular),
            "code_lines": sum(f.get("text_lines", 0) for f in regular
                              if Path(f["path"]).suffix.lower() in CODE_EXT),
        },
        "by_top": {k: by_top[k] for k in sorted(by_top)},
        "by_component": {k: groups[k] for k in sorted(groups)},
        "buckets": {k: buckets[k] for k in sorted(buckets)},
        "extensions": {k: ext_all[k] for k in sorted(ext_all, key=lambda k: -ext_all[k]["bytes"])},
    }
    (HERE / "code-index.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    (HERE / "crate-index.json").write_text(json.dumps(crate_index(), ensure_ascii=False, indent=2) + "\n")

    modules = {
        "rattle_compiler": module_dirs(SOURCE / "rattle/compiler"),
        "rattle_logic": module_dirs(SOURCE / "rattle/logic"),
        "rattle_library": module_dirs(SOURCE / "rattle/library"),
        "rattle_backend": module_dirs(SOURCE / "rattle/compiler/backend"),
        "rattle_examples": module_dirs(SOURCE / "rattle/examples"),
        "x86_lean": module_dirs(SOURCE / "x86-model/x86/lean/X86"),
    }
    (HERE / "module-index.json").write_text(json.dumps(modules, ensure_ascii=False, indent=2) + "\n")
    (HERE / "test-index.json").write_text(json.dumps(test_index(files), ensure_ascii=False, indent=2) + "\n")

    with open(HERE / "source-manifest.sha256", "w") as out:
        for f in files:
            out.write(f"{f['sha256']}  {f['path']}\n")

    snap = {
        "files": len(files), "regular_files": len(regular), "symlinks": len(links),
        "bytes": summary["counts"]["bytes"], "text_lines": summary["counts"]["text_lines"],
        "code_lines": summary["counts"]["code_lines"],
    }
    (HERE / "snapshot.json").write_text(json.dumps(snap, indent=2) + "\n")
    print(json.dumps(snap, ensure_ascii=False))


if __name__ == "__main__":
    main()
