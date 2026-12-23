#!/usr/bin/env python3
"""A deeper structural pass over Rattle `.rt` files.

The previous pass (index_ast.py) counts tokens and declarations by group.
This pass reconstructs function spans by balanced braces and turns the
scanner output into two reproducible artifacts:

  deep-functions.json — one record per braced function (name, line span,
                        token count, pub flag, path kind, contract words);
  deep-index.json     — aggregate tables and ranked lists.

This is still a lexical, not semantic, index.  It does not resolve names,
types or calls and must not be presented as a compiler AST.
"""
from __future__ import annotations

import json
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import index_ast as ia  # noqa: E402  (loads tree-sitter paths itself)

SOURCE = ia.SOURCE
OUT = HERE / "deep-index.json"
OUT_FUNCTIONS = HERE / "deep-functions.json"


def kind_of(rel: str) -> str:
    parts = set(rel.split("/"))
    if "tests" in parts or "benches" in parts:
        return "test"
    if "third_party" in parts:
        return "third_party"
    if "examples" in parts:
        return "example"
    return "production"


def median_or_zero(xs):
    return statistics.median(xs) if xs else 0


def round2(x):
    return round(x + 1e-12, 2)


def extract_functions():
    """Return (records, unmatched).

    After `fn NAME` a `{` at paren/bracket depth 0 is *not necessarily the
    body*: Rattle spells contracts as `requires { ... }` and
    `ensures { ... }` before it.  So a balanced block is skipped when it
    directly follows one of those keywords; the next top-level `{` is the
    body.  A `;` at that depth is a bodyless declaration (trait method etc.).
    Braces are balanced inside the token stream; comments/strings have already
    been removed by rattle_tokens.
    """
    files = ia.walk_regular(SOURCE / "rattle", ".rt")
    records = []
    unmatched = []
    for fp in files:
        rel = fp.relative_to(SOURCE).as_posix()
        toks = ia.rattle_tokens(fp.read_text(errors="ignore"))
        group = ia.group_rt(rel)
        kind = kind_of(rel)
        i = 0
        while i < len(toks):
            tok, line = toks[i]
            if tok != "fn" or i + 1 >= len(toks) or not ia.TOKEN_WORD.match(toks[i + 1][0]):
                i += 1
                continue
            name = toks[i + 1][0]
            start_line = line
            pub = "pub" in [w for w, _ in toks[max(0, i - 5):i]]
            par = br = 0
            op = None
            contract_pending = False
            j = i + 2
            while j < len(toks):
                w = toks[j][0]
                if w in ("requires", "ensures"):
                    # The next top-level brace belongs to a contract clause,
                    # not to the function body.  It may contain nested braces.
                    contract_pending = True
                    j += 1
                    continue
                if w == "(":
                    par += 1
                elif w == ")":
                    par = max(0, par - 1)
                elif w == "[":
                    br += 1
                elif w == "]":
                    br = max(0, br - 1)
                elif w == "{" and par == 0 and br == 0:
                    if contract_pending:
                        depth = 0
                        k = j
                        while k < len(toks):
                            if toks[k][0] == "{":
                                depth += 1
                            elif toks[k][0] == "}":
                                depth -= 1
                                if depth == 0:
                                    break
                            k += 1
                        if k >= len(toks):
                            unmatched.append({"path": rel, "name": name, "line": start_line,
                                              "reason": "unbalanced contract braces after `fn`"})
                            j = len(toks)
                            break
                        j = k + 1
                        contract_pending = False
                        continue
                    op = j
                    break
                elif w == ";" and par == 0 and br == 0:
                    break
                j += 1
            if op is None:
                i += 1
                continue
            depth = 0
            k = op
            while k < len(toks):
                if toks[k][0] == "{":
                    depth += 1
                elif toks[k][0] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                k += 1
            if k >= len(toks):
                unmatched.append({"path": rel, "name": name, "line": start_line,
                                  "reason": "unbalanced braces after `fn`"})
                i += 1
                continue
            span = toks[i:k + 1]  # `fn` token through closing body brace, including signature/contracts
            records.append({
                "path": rel, "group": group, "kind": kind,
                "name": name, "line": start_line, "end_line": toks[k][1],
                "lines": toks[k][1] - start_line + 1,
                "body_tokens": k - op + 1,
                "pub": pub,
                "requires": sum(1 for w, _ in span if w == "requires"),
                "ensures": sum(1 for w, _ in span if w == "ensures"),
                "ghost": sum(1 for w, _ in span if w == "ghost"),
            })
            i += 1
    return records, unmatched


def main():
    t0 = datetime.now(timezone.utc)
    records, unmatched = extract_functions()
    ast = json.loads((HERE / "ast-index.json").read_text())
    rt = ast["rattle"]
    rows = json.loads((HERE / "ast-deep.json").read_text())["rattle_rows"]
    by_group_raw = rt["groups"]
    by_kind = defaultdict(lambda: Counter(files=0, body_functions=0, body_tokens=0,
                                          contract_words=0, lines_total=0))
    for r in records:
        b = by_kind[r["kind"]]
        b["body_functions"] += 1
        b["body_tokens"] += r["body_tokens"]
        b["contract_words"] += r["requires"] + r["ensures"]
        b["lines_total"] += r["lines"]
    for fp in ia.walk_regular(SOURCE / "rattle", ".rt"):
        rel = fp.relative_to(SOURCE).as_posix()
        by_kind[kind_of(rel)]["files"] += 1

    all_lines = [r["lines"] for r in records]
    all_tokens = [r["body_tokens"] for r in records]
    all_contract = [r["requires"] + r["ensures"] for r in records]

    def top_functions(key, limit=25):
        return sorted(records, key=lambda r: (-r[key], -r["lines"], r["path"], r["name"]))[:limit]

    def pub_record(r):
        return {**r, "contract_words": r["requires"] + r["ensures"]}

    # Contract metrics are token frequencies over the whole file (as in ast-deep).
    group_contract = {}
    for g, v in by_group_raw.items():
        fn = v["functions"] or 1
        group_contract[g] = {
            "files": v["files"], "fn_tokens": v["functions"],
            "pub_functions": v["pub_functions"], "requires": v["requires"],
            "ensures": v["ensures"], "ghost": v["ghost"], "unsafe": v["unsafe"],
            "clauses_per_fn": round2((v["requires"] + v["ensures"]) / fn),
            "ghost_per_fn": round2(v["ghost"] / fn),
        }
    top_contract_files = sorted(
        rows, key=lambda r: (-(r.get("requires", 0) + r.get("ensures", 0)), r["path"]))[:25]
    dense = [r for r in rows if r.get("functions", 0) >= 10]
    top_dense = sorted(
        dense, key=lambda r: (-(r.get("requires", 0) + r.get("ensures", 0)) / r["functions"], r["path"]))[:25]

    # Grouped span stats (only body-bearing functions).
    by_group = defaultdict(list)
    for r in records:
        by_group[r["group"]].append(r)
    group_stats = []
    for g in sorted(by_group):
        xs = by_group[g]
        ls = [x["lines"] for x in xs]
        tk = [x["body_tokens"] for x in xs]
        group_stats.append({
            "group": g, "body_functions": len(xs),
            "fn_tokens": by_group_raw.get(g, {}).get("functions", 0),
            "lines_median": median_or_zero(ls), "lines_max": max(ls),
            "body_tokens_median": median_or_zero(tk),
            "lines_total": sum(ls),
            "lines_ge_100": sum(1 for x in ls if x >= 100),
        })
    group_stats.sort(key=lambda x: (-x["body_functions"], x["group"]))

    out = {
        "schema": 1,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": str(SOURCE),
        "artifact_seconds": round((datetime.now(timezone.utc) - t0).total_seconds(), 1),
        "method": {
            "language": "Rattle .rt",
            "scanner": "index_ast.rattle_tokens (comment/string aware, not the compiler parser)",
            "function_span": "after fn NAME, skip balanced `{...}` blocks introduced by requires/ensures; first remaining `{` at paren/bracket depth 0 is the body; `;` means bodyless",
            "limits": "lexical names only; no type/name resolution, no calls, no macro expansion; lines include blanks/comments between first and last token",
            "kind": "tests/benches => test; third_party => third_party; examples => example; else production",
        },
        "totals": {
            "rt_files": rt["files"], "rt_tokens": rt["tokens"],
            "fn_tokens": sum(g["functions"] for g in by_group_raw.values()),
            "pub_fn_tokens": sum(g["pub_functions"] for g in by_group_raw.values()),
            "body_functions": len(records), "unmatched": len(unmatched),
            "bodyless_declarations": (sum(g["functions"] for g in by_group_raw.values())
                                      - len(records) - len(unmatched)),
            "body_tokens": sum(all_tokens), "body_lines": sum(all_lines),
            "lines_median": median_or_zero(all_lines),
            "lines_mean": round2(sum(all_lines) / len(all_lines)),
            "body_tokens_median": median_or_zero(all_tokens),
            "lines_ge_50": sum(1 for x in all_lines if x >= 50),
            "lines_ge_100": sum(1 for x in all_lines if x >= 100),
            "lines_le_5": sum(1 for x in all_lines if x <= 5),
            "contract_words_in_function_spans": sum(all_contract),
            "body_functions_with_contract": sum(1 for x in all_contract if x > 0),
        },
        "by_kind": {k: dict(v) for k, v in sorted(by_kind.items())},
        "by_group": group_stats,
        "contract_by_group": group_contract,
        "top_production_functions_by_lines": [pub_record(x) for x in sorted(
            (r for r in records if r["kind"] == "production"),
            key=lambda r: (-r["lines"], -r["body_tokens"], r["path"]),)[:25]],
        "top_production_functions_by_tokens": [pub_record(x) for x in sorted(
            (r for r in records if r["kind"] == "production"),
            key=lambda r: (-r["body_tokens"], -r["lines"], r["path"]),)[:25]],
        "top_files_by_body_functions": [
            {"path": p, "body_functions": v}
            for p, v in Counter(r["path"] for r in records).most_common(25)
        ],
        "top_functions_by_lines": [pub_record(x) for x in top_functions("lines")],
        "top_functions_by_tokens": [pub_record(x) for x in top_functions("body_tokens")],
        "top_functions_by_contract_words": [
            pub_record(x) for x in sorted(records, key=lambda r: (-(r["requires"] + r["ensures"]), -r["lines"], r["path"]))[:25]
        ],
        "top_files_by_contract_words": top_contract_files,
        "top_files_by_contract_density": top_dense,
        "unmatched": unmatched,
        "inputs": ["ast-index.json", "ast-deep.json"],
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    OUT_FUNCTIONS.write_text(json.dumps({
        "schema": 1, "generated_at_utc": out["generated_at_utc"],
        "source": str(SOURCE), "policy": out["method"], "functions": records,
    }, ensure_ascii=False) + "\n")
    print(json.dumps({
        "body_functions": len(records), "unmatched": len(unmatched),
        "lines_median": out["totals"]["lines_median"],
        "lines_ge_100": out["totals"]["lines_ge_100"],
        "files": len(records) and len({r["path"] for r in records}),
        "bytes": OUT.stat().st_size + OUT_FUNCTIONS.stat().st_size,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
