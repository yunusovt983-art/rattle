#!/usr/bin/env python3
"""AST census for the Rattle snapshot.

Parsers:
  * AnTT .antt  — the grammar shipped in antt/editors/tree-sitter, built with
    tree-sitter 0.27.3 into <workspace>/.tmp/rattle-ast/libantt.dylib.
  * Rust .rs    — tree_sitter_rust 0.24.2 / tree_sitter 0.26.1 (syntax tree only).
  * Rattle .rt  — no tree-sitter grammar exists in the snapshot.  We use a
    comment/string-aware token scanner and a structural item count; this is
    explicitly not the compiler's parser and is named "scanner" everywhere.

Regular files only: symlinks are skipped (the manifest counts them separately).
AnTT's .core.antt files are excluded because the shipped grammar documents that
it does not read the kernel's core format.

Run with:
  PYTHONPATH=.tmp/rattle-ast/pylib python3 index_ast.py
"""
from __future__ import annotations

import ctypes
import json
import os
import re
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
VAULT = HERE.parents[1]
WORKSPACE = VAULT.parents[1]
SOURCE = WORKSPACE / "reference_Language" / "rattle-main"
TMP = WORKSPACE / ".tmp" / "rattle-ast"
PYLIB = TMP / "pylib"
sys.path.insert(0, str(PYLIB))

try:
    from tree_sitter import Language, Parser
    import tree_sitter_rust
except Exception as exc:  # pragma: no cover - user-facing guard
    raise SystemExit(
        "AST dependencies missing. Run build_ast_env.sh or:\n"
        "  python3 -m pip install --target .tmp/rattle-ast/pylib "
        "tree-sitter==0.26.1 tree-sitter-rust==0.24.2\n"
        f"({exc})"
    ) from exc

ANTT_LIB = next((p for p in (TMP / "libantt.dylib", TMP / "libantt.so") if p.exists()), None)
if ANTT_LIB is None:
    raise SystemExit(
        "AnTT parser missing. Run build_ast_env.sh; expected libantt.dylib or libantt.so in " + str(TMP)
    )

antt_lib = ctypes.CDLL(str(ANTT_LIB))
antt_symbol = antt_lib.tree_sitter_antt
antt_symbol.restype = ctypes.c_void_p
ANTT_LANG = Language(antt_symbol())
RUST_LANG = Language(tree_sitter_rust.language())
ANTT_PARSER = Parser(ANTT_LANG)
RUST_PARSER = Parser(RUST_LANG)

TOKEN_WORD = re.compile(r"^[A-Za-z_]\w*$")


def group_antt(rel: str) -> str:
    p = rel.split("/")
    if p[0] == "rattle":
        if len(p) > 2 and p[1] in {"compiler", "library", "logic"}:
            return "/".join(p[:3])
        return "/".join(p[:2])
    if p[0] == "antt":
        if len(p) > 2 and p[1] in {"crates", "kernels"}:
            return "/".join(p[:3])
        return "/".join(p[:2])
    if p[0] == "x86-model":
        return "/".join(p[:2])
    return p[0]


def group_rt(rel: str) -> str:
    p = rel.split("/")
    if p and p[0] == "rattle":
        p = p[1:]
    if p and p[0] in {"compiler", "library"}:
        return "/".join(p[:2])
    return p[0] if p else "rattle"


def group_rust(rel: str) -> str:
    p = rel.split("/")
    if len(p) > 2 and p[1] == "crates":
        return p[2]
    if len(p) > 2 and p[1] == "kernels":
        return "kernel/" + p[2]
    if len(p) > 2 and p[1] == "tools":
        return "tools/" + p[2]
    if len(p) > 1 and p[1] == "mathlib":
        return "mathlib/tools"
    return p[1] if len(p) > 1 else p[0]


def walk_regular(root: Path, suffix: str):
    out = []
    for cur, dirs, files in os.walk(root, followlinks=False):
        for fn in files:
            if not fn.endswith(suffix):
                continue
            p = Path(cur) / fn
            if p.is_symlink() or not p.is_file():
                continue
            out.append(p)
    out.sort()
    return out


# ---------------------------------------------------------------------------
# AnTT .antt via the repo's tree-sitter grammar
# ---------------------------------------------------------------------------

def parse_antt():
    files = walk_regular(SOURCE, ".antt")
    core = [p for p in files if p.name.endswith(".core.antt")]
    files = [p for p in files if not p.name.endswith(".core.antt")]
    top = Counter()
    groups = defaultdict(lambda: {
        "files": 0, "bytes": 0, "nodes": 0, "parse_errors": 0,
        "top": Counter(),
    })
    rows = []
    errors = []
    nfiles = 0
    total_nodes = 0
    total_bytes = 0
    topfiles_nodes = []
    topfiles_signatures = []
    t0 = time.time()
    for fp in files:
        rel = fp.relative_to(SOURCE).as_posix()
        data = fp.read_bytes()
        tree = ANTT_PARSER.parse(data)
        nfiles += 1
        total_bytes += len(data)
        nodes = tree.root_node.descendant_count
        total_nodes += nodes
        gname = group_antt(rel)
        g = groups[gname]
        g["files"] += 1
        g["bytes"] += len(data)
        g["nodes"] += nodes

        local = Counter()
        for ch in tree.root_node.children:
            local[ch.type] += 1
            top[ch.type] += 1
            g["top"][ch.type] += 1

        if tree.root_node.has_error:
            g["parse_errors"] += 1
            errors.append(rel)

        rows.append({
            "path": rel, "lang": "antt", "group": gname,
            "bytes": len(data), "nodes": nodes,
            "signatures": local["signature"], "clauses": local["clause"],
            "records": local["record_declaration"], "data": local["data_declaration"],
            "mods": local["mod_declaration"], "uses": local["use_declaration"],
        })
        topfiles_nodes.append({"path": rel, "nodes": nodes, "bytes": len(data)})
        topfiles_signatures.append({"path": rel, "signatures": local["signature"],
                                     "clauses": local["clause"], "nodes": nodes})

    # Import namespace counts from top-level use_declaration text.
    imports = Counter()
    import_re = re.compile(r"(?:from|use)\s+([A-Za-z_][\w.-]*)")
    for fp in files:
        tree = ANTT_PARSER.parse(fp.read_bytes())
        for ch in tree.root_node.children:
            if ch.type == "use_declaration":
                m = import_re.match(ch.text.decode("utf-8", "ignore").strip())
                if m:
                    imports[m.group(1)] += 1

    return {
        "files": nfiles, "bytes": total_bytes, "nodes": total_nodes,
        "core_antt_excluded": len(core),
        "parse_errors": len(errors), "error_paths": errors,
        "top_level": dict(top.most_common()),
        "by_group": {
            k: {**v, "top": dict(v["top"].most_common())}
            for k, v in sorted(groups.items(), key=lambda kv: -kv[1]["nodes"])
        },
        "top_files_by_nodes": sorted(topfiles_nodes, key=lambda x: -x["nodes"])[:20],
        "top_files_by_signatures": sorted(
            topfiles_signatures, key=lambda x: -x["signatures"])[:20],
        "top_import_namespaces": imports.most_common(40),
        "rows": rows,
        "seconds": round(time.time() - t0, 1),
    }


# ---------------------------------------------------------------------------
# AnTT host .rs via tree-sitter-rust
# ---------------------------------------------------------------------------

RUST_KINDS = {
    "function_item": "functions",
    "impl_item": "impls",
    "struct_item": "structs",
    "enum_item": "enums",
    "trait_item": "traits",
    "call_expression": "calls",
    "match_expression": "matches",
    "if_expression": "ifs",
    "loop_expression": "loops",
    "unsafe_block": "unsafe_blocks",
    "attribute_item": "attributes",
}


def is_rust_test(rel: str) -> bool:
    parts = rel.split("/")
    if any(x in {"tests", "benches"} for x in parts):
        return True
    return parts[-1].endswith("tests.rs") or parts[-1] == "tests.rs"


def parse_rust():
    files = walk_regular(SOURCE / "antt", ".rs")
    all_top = Counter()
    types = Counter()
    groups = defaultdict(lambda: {
        "files": 0, "bytes": 0, "nodes": 0, "functions": 0,
        "methods": 0, "impls": 0, "structs": 0, "enums": 0,
        "traits": 0, "calls": 0, "matches": 0, "ifs": 0,
        "loops": 0, "unsafe_blocks": 0, "attributes": 0,
    })
    prod = Counter()
    tests = Counter()
    rows = []
    errors_paths = []
    funcs = []
    top_traits = Counter()
    trait_names = Counter()
    owner_methods = Counter()
    type_methods = Counter()
    t0 = time.time()
    total_nodes = total_bytes = 0
    topfiles = []
    for fp in files:
        rel = fp.relative_to(SOURCE).as_posix()
        data = fp.read_bytes()
        tree = RUST_PARSER.parse(data)
        total_bytes += len(data)
        root = tree.root_node
        nodes = root.descendant_count
        total_nodes += nodes
        group = group_rust(rel)
        istest = is_rust_test(rel)
        g = groups[group]
        g["files"] += 1
        g["bytes"] += len(data)
        g["nodes"] += nodes

        local = Counter()
        for ch in root.children:
            all_top[ch.type] += 1

        # A single traversal gives aggregate node kinds, method ownership and
        # the top function table. `in_impl` is carried down the tree.
        stack = [(root, False)]
        while stack:
            node, in_impl = stack.pop()
            nt = node.type
            types[nt] += 1
            local[nt] += 1
            if nt == "trait_item":
                nm = node.child_by_field_name("name")
                if nm:
                    trait_names[nm.text.decode("utf-8", "ignore")] += 1
            if nt == "function_item":
                g["functions"] += 1
                local["functions"] += 1
                if in_impl:
                    g["methods"] += 1
                    local["methods"] += 1
                nm = node.child_by_field_name("name")
                name = nm.text.decode("utf-8", "ignore") if nm else "?"
                span = node.end_point[0] - node.start_point[0] + 1
                funcs.append({
                    "lines": span, "line": node.start_point[0] + 1,
                    "name": name, "path": rel, "group": group,
                    "test": istest, "method": in_impl,
                })
            elif nt in RUST_KINDS:
                g[RUST_KINDS[nt]] += 1
                local[RUST_KINDS[nt]] += 1
            if nt == "impl_item":
                tr = node.child_by_field_name("trait")
                if tr:
                    top_traits[tr.text.decode("utf-8", "ignore").split("<")[0]] += 1
            next_in_impl = in_impl or nt in ("impl_item", "trait_item")
            for c in node.children:
                stack.append((c, next_in_impl))

        if tree.root_node.has_error:
            errors_paths.append(rel)

        # per-file rows are compact; per-node local counts only where useful
        rows.append({
            "path": rel, "lang": "rs", "group": group,
            "bytes": len(data), "nodes": nodes,
            "functions": local["functions"], "methods": local["methods"],
            "impls": local["impls"], "structs": local["structs"],
            "enums": local["enums"], "traits": local["traits"],
            "calls": local["calls"], "unsafe_blocks": local["unsafe_blocks"],
            "test": istest,
        })
        if not istest:
            topfiles.append({"path": rel, "nodes": nodes, "functions": local["functions"],
                             "calls": local["calls"]})
            for key in ("functions", "methods", "impls", "structs", "enums", "traits",
                        "calls", "matches", "ifs", "loops", "unsafe_blocks"):
                prod[key] += local[key]
            prod["files"] += 1
            prod["nodes"] += nodes
        else:
            tests["files"] += 1
            tests["nodes"] += nodes
            tests["functions"] += local["functions"]
            tests["methods"] += local["methods"]

    # `owner_methods` / `type_methods`: a second tiny pass is cheaper to reason
    # about than carrying an owner string in the main stack.
    for fp in files:
        rel = fp.relative_to(SOURCE).as_posix()
        tree = RUST_PARSER.parse(fp.read_bytes())
        stack = [(tree.root_node, None)]
        while stack:
            node, owner = stack.pop()
            if node.type == "impl_item":
                tr = node.child_by_field_name("trait")
                ty = node.child_by_field_name("type")
                if tr:
                    owner = tr.text.decode("utf-8", "ignore").split("<")[0]
                elif ty:
                    owner = "type:" + ty.text.decode("utf-8", "ignore").split("<")[0]
            elif node.type == "function_item" and owner:
                if owner.startswith("type:"):
                    type_methods[owner[5:]] += 1
                else:
                    owner_methods[owner] += 1
            for c in node.children:
                stack.append((c, owner))

    prodfuncs = [f for f in funcs if not f["test"]]
    prodfuncs.sort(key=lambda x: (-x["lines"], x["path"], x["line"]))
    return {
        "files": len(files), "bytes": total_bytes, "nodes": total_nodes,
        "parse_errors": len(errors_paths), "error_paths": errors_paths,
        "top_level": dict(all_top.most_common()),
        "types": dict(types.most_common(50)),
        "groups": dict(groups),
        "prod": dict(prod), "tests": dict(tests),
        "top_functions": prodfuncs[:40],
        "top_test_functions": sorted(
            [f for f in funcs if f["test"]], key=lambda x: -x["lines"])[:25],
        "top_files": sorted(topfiles, key=lambda x: -x["nodes"])[:25],
        "top_traits_implemented": top_traits.most_common(30),
        "top_traits_defined": trait_names.most_common(30),
        "top_trait_impl_methods": owner_methods.most_common(25),
        "top_type_methods": type_methods.most_common(25),
        "rows": rows,
        "seconds": round(time.time() - t0, 1),
    }


# ---------------------------------------------------------------------------
# Rattle .rt — structural token scanner (not the compiler's parser)
# ---------------------------------------------------------------------------

def rattle_tokens(src: str):
    """Yield (word-or-punctuation, line). Comments and string bodies are skipped."""
    i = 0
    n = len(src)
    line = 1
    out = []
    while i < n:
        c = src[i]
        if c == "\n":
            line += 1
            i += 1
            continue
        if c.isspace():
            i += 1
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            i += 2
            while i < n and src[i] != "\n":
                i += 1
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "*":
            depth = 1
            i += 2
            while i < n and depth:
                if src.startswith("/*", i):
                    depth += 1
                    i += 2
                elif src.startswith("*/", i):
                    depth -= 1
                    i += 2
                else:
                    if src[i] == "\n":
                        line += 1
                    i += 1
            continue
        # raw strings: r"...", r#"..."#, br#...
        if c in "rb" and (c == "r" or (i + 1 < n and src[i + 1] == "r")):
            j = i
            if j < n and src[j] == "b":
                j += 1
            if j < n and src[j] == "r":
                j += 1
            k = j
            while k < n and src[k] == "#":
                k += 1
            if k < n and src[k] == '"':
                hashes = k - j
                i = k + 1
                close = '"' + "#" * hashes
                pos = src.find(close, i)
                if pos == -1:
                    break
                line += src.count("\n", i, pos)
                i = pos + len(close)
                continue
        if c == '"':
            i += 1
            while i < n:
                if src[i] == "\\":
                    i += 2
                    continue
                if src[i] == '"':
                    i += 1
                    break
                if src[i] == "\n":
                    line += 1
                i += 1
            continue
        if c == "'":
            # A lifetime ('a) is an apostrophe plus identifier; a char literal
            # starts with neither an identifier nor an underscore, or closes
            # on the next character (`'a'`).  Skip escapes inside literals.
            if (i + 2 < n and (src[i + 1].isalpha() or src[i + 1] == "_")
                    and src[i + 2] != "'"):
                i += 1
                continue
            j = i + 1
            while j < n and src[j] not in "\n'":
                if src[j] == "\\":
                    j += 2
                else:
                    j += 1
            if j < n and src[j] == "'":
                line += src.count("\n", i, j)
                i = j + 1
                continue
            i += 1
            continue
        if c.isalpha() or c == "_":
            j = i + 1
            while j < n and (src[j].isalnum() or src[j] == "_"):
                j += 1
            out.append((src[i:j], line))
            i = j
            continue
        if c.isdigit():
            j = i + 1
            while j < n and (src[j].isalnum() or src[j] in "._"):
                j += 1
            out.append((src[i:j], line))
            i = j
            continue
        out.append((c, line))
        i += 1
    return out


def parse_rattle():
    files = walk_regular(SOURCE / "rattle", ".rt")
    groups = defaultdict(lambda: {
        "files": 0, "bytes": 0, "tokens": 0, "functions": 0, "pub_functions": 0,
        "structs": 0, "enums": 0, "traits": 0, "impls": 0, "mods": 0,
        "uses": 0, "requires": 0, "ensures": 0, "unsafe": 0, "ghost": 0,
        "attributes": 0,
    })
    rows = []
    errors = []
    topfiles = []
    attr_patterns = Counter()
    t0 = time.time()
    total_bytes = total_tokens = 0
    for fp in files:
        rel = fp.relative_to(SOURCE).as_posix()
        text = fp.read_text(errors="ignore")
        toks = rattle_tokens(text)
        grp = group_rt(rel)
        g = groups[grp]
        g["files"] += 1
        g["bytes"] += len(text.encode("utf-8", "ignore"))
        g["tokens"] += len(toks)
        total_bytes += len(text.encode("utf-8", "ignore"))
        total_tokens += len(toks)
        local = Counter()
        for j, (tok, _ln) in enumerate(toks):
            nxt = toks[j + 1][0] if j + 1 < len(toks) else ""
            prev = [w for w, _ in toks[max(0, j - 5):j]]
            if tok == "fn" and TOKEN_WORD.match(nxt):
                g["functions"] += 1
                local["functions"] += 1
                if "pub" in prev:
                    g["pub_functions"] += 1
                    local["pub_functions"] += 1
            elif tok == "struct" and TOKEN_WORD.match(nxt):
                g["structs"] += 1
                local["structs"] += 1
            elif tok == "enum" and TOKEN_WORD.match(nxt):
                g["enums"] += 1
                local["enums"] += 1
            elif tok == "trait" and TOKEN_WORD.match(nxt):
                g["traits"] += 1
                local["traits"] += 1
            elif tok == "impl":
                g["impls"] += 1
                local["impls"] += 1
            elif tok == "mod" and TOKEN_WORD.match(nxt):
                g["mods"] += 1
                local["mods"] += 1
            elif tok == "use":
                g["uses"] += 1
                local["uses"] += 1
            elif tok == "requires":
                g["requires"] += 1
                local["requires"] += 1
            elif tok == "ensures":
                g["ensures"] += 1
                local["ensures"] += 1
            elif tok == "unsafe":
                g["unsafe"] += 1
                local["unsafe"] += 1
            elif tok == "ghost":
                g["ghost"] += 1
                local["ghost"] += 1
            if tok == "#" and j + 2 < len(toks) and toks[j + 1][0] == "[":
                k = j + 2
                parts = []
                while k < len(toks) and toks[k][0] != "]" and len(parts) < 3:
                    parts.append(toks[k][0])
                    k += 1
                name = "".join(parts)
                if name in {"test", "total", "never_panics", "unconfined", "partial"}:
                    attr_patterns[name] += 1
                    local["attributes"] += 1
        topfiles.append({"path": rel, "functions": local["functions"],
                         "tokens": len(toks)})
        rows.append({
            "path": rel, "lang": "rt", "group": grp, "bytes": len(text.encode("utf-8", "ignore")),
            "tokens": len(toks), **{k: local[k] for k in (
                "functions", "pub_functions", "structs", "enums", "traits", "impls",
                "mods", "uses", "requires", "ensures", "unsafe", "ghost")},
        })

    topfiles.sort(key=lambda x: (-x["functions"], x["path"]))
    return {
        "files": len(files), "bytes": total_bytes, "tokens": total_tokens,
        "groups": dict(groups),
        "rows": rows,
        "top_files": topfiles[:30],
        "selected_attributes": dict(attr_patterns),
        "seconds": round(time.time() - t0, 1),
    }


def main():
    out_dir = HERE
    antt = parse_antt()
    rust = parse_rust()
    rt = parse_rattle()

    # Aggregate common totals.
    ant_all = antt["top_level"]
    ant_summary = {
        "files": antt["files"], "bytes": antt["bytes"], "nodes": antt["nodes"],
        "parse_errors": antt["parse_errors"], "core_antt_excluded": antt["core_antt_excluded"],
    }
    antt_summary = {k: v for k, v in antt.items() if k not in {"rows"}}

    # Write a compact top-level index and the per-file / top-symbol detail.
    index = {
        "schema": 1,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": str(SOURCE),
        "policy": "regular files only; symlinks skipped; .core.antt excluded",
        "parsers": {
            "antt": {"tool": "tree-sitter-antt grammar from antt/editors/tree-sitter",
                     "tree_sitter": "0.26.1", "grammar_abi": ANTT_LANG.abi_version,
                     "files": antt["files"], "errors": antt["parse_errors"]},
            "rust": {"tool": "tree_sitter_rust 0.24.2 / tree-sitter 0.26.1",
                     "files": rust["files"], "errors": rust["parse_errors"]},
            "rattle": {"tool": "structural token scanner (no tree-sitter grammar in snapshot)",
                       "files": rt["files"], "limitation": "not a parser; token/brace-aware item count only"},
        },
        "antt": antt_summary,
        "rust": {k: v for k, v in rust.items() if k not in {"rows"}},
        "rattle": {k: v for k, v in rt.items() if k not in {"rows"}},
        "seconds": {"antt": antt["seconds"], "rust": rust["seconds"], "rattle": rt["seconds"]},
    }
    (out_dir / "ast-index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n")
    (out_dir / "ast-deep.json").write_text(json.dumps({
        "policy": index["policy"],
        "antt_rows": antt["rows"],
        "rust_rows": rust["rows"],
        "rattle_rows": rt["rows"],
    }, ensure_ascii=False) + "\n")
    print(json.dumps({
        "antt_files": antt["files"], "antt_nodes": antt["nodes"],
        "rust_files": rust["files"], "rust_nodes": rust["nodes"],
        "rattle_files": rt["files"], "rattle_tokens": rt["tokens"],
        "seconds": index["seconds"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
