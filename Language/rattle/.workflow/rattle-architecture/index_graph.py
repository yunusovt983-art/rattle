#!/usr/bin/env python3
"""Syntactic graph census for the AnTT Rust host (tree-sitter-rust only).

The AST index counts call_expression nodes but intentionally stops there.
This pass asks what those nodes can and cannot tell us about the architecture:

  * call-site names by syntactic form (identifier / field_expression / ...);
  * name-to-definition candidates in the same Rust corpus (name-only matching;
    no type checking, no trait resolution, no namespace resolution);
  * impl blocks by owner: how many files carry the same context type.

Nothing here is a compiler-resolved call graph.  Two definitions with one
name (for example Option::is_none vs the kernel's own is_none) collide in the
name index; the report keeps that limit explicit in every consumer.

Run:
  PYTHONPATH=.tmp/rattle-ast/pylib python3 index_graph.py
"""
from __future__ import annotations

import json
import re
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import index_ast as ia  # noqa: E402  (loads tree-sitter paths itself)

OUT = HERE / "ast-graph-index.json"

# The trailing identifier after a path/method chain.  It is a *name*, not a
# resolved symbol.  Generic turbofish and scoped identifiers are unwrapped
# below before this fallback is used.
_TAIL_WORD = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*$")
_UNNAMEABLE = {"parenthesized_expression", "try_expression", "break_expression",
               "self", "call_expression"}


def callee_name(fn_node):
    """Return (terminal_name, form_type) for a call_expression's function field."""
    if fn_node is None:
        return None, None
    form = fn_node.type
    node = fn_node
    while node is not None:
        t = node.type
        if t == "identifier":
            return node.text.decode("utf-8", "ignore"), form
        if t == "field_expression":
            f = node.child_by_field_name("field")
            if f is not None:
                return f.text.decode("utf-8", "ignore"), form
            return None, form
        if t == "scoped_identifier":
            f = node.child_by_field_name("name")
            if f is not None:
                return f.text.decode("utf-8", "ignore"), form
            return None, form
        if t == "generic_function":
            node = node.child_by_field_name("function")
            continue
        if t in _UNNAMEABLE:
            return None, form
        m = _TAIL_WORD.search(node.text.decode("utf-8", "ignore"))
        return (m.group(1) if m else None), form
    return None, form


def scan_rust():
    files = ia.walk_regular(ia.SOURCE / "antt", ".rs")
    defs = []  # (path, group, name, line, end_line, in_impl, is_test)
    calls = []  # (caller_definition_index, terminal_name, syntactic_form)
    outside = 0
    unnamed = 0
    forms = Counter()
    forms_inside = Counter()
    impl_blocks = 0
    trait_impls = 0
    inherent_impls = 0
    owner_files = defaultdict(set)
    owner_blocks = Counter()
    owner_groups = defaultdict(Counter)
    t0 = time.time()

    for fp in files:
        rel = fp.relative_to(ia.SOURCE).as_posix()
        group = ia.group_rust(rel)
        is_test = ia.is_rust_test(rel)
        tree = ia.RUST_PARSER.parse(fp.read_bytes())
        if tree.root_node.has_error:
            # The public ast-index records 4 parse-error files; they stay in
            # the denominator just like there.  A parse error is an upper
            # bound on the census, not a skipped file.
            pass
        stack = [(tree.root_node, None)]
        while stack:
            node, cur = stack.pop()
            nt = node.type
            if nt == "function_item":
                nm = node.child_by_field_name("name")
                name = nm.text.decode("utf-8", "ignore") if nm else "?"
                idx = len(defs)
                defs.append({
                    "path": rel, "group": group, "name": name,
                    "line": node.start_point[0] + 1,
                    "end_line": node.end_point[0] + 1,
                    "in_impl": cur is not None, "test": is_test,
                })
                cur = idx
            elif nt == "call_expression":
                name, form = callee_name(node.child_by_field_name("function"))
                forms[form or "none"] += 1
                if name is None:
                    unnamed += 1
                elif cur is None:
                    outside += 1
                else:
                    forms_inside[form or "none"] += 1
                    calls.append((cur, name, form or "none"))
            elif nt == "impl_item":
                tr = node.child_by_field_name("trait")
                ty = node.child_by_field_name("type")
                impl_blocks += 1
                if tr is not None:
                    trait_impls += 1
                    # A trait name is not a type owner; count only its known
                    # syntactic target in the impl census below.
                else:
                    inherent_impls += 1
                    if ty is not None:
                        raw = ty.text.decode("utf-8", "ignore").split("<")[0].strip()
                        if raw:
                            owner_files[raw].add(rel)
                            owner_blocks[raw] += 1
                            owner_groups[raw][group] += 1
            for child in node.children:
                stack.append((child, cur))

    byname = defaultdict(list)
    for i, d in enumerate(defs):
        byname[d["name"]].append(i)

    call_count = Counter(name for _, name, _ in calls)
    matched_names = {n for n in call_count if n in byname}
    unique_names = {n for n in call_count if len(byname.get(n, ())) == 1}

    def call_count_for(names):
        return sum(call_count[n] for n in names)

    # Name-level candidates only; these numbers show why a real call graph
    # needs type/name resolution.
    match_sites = sum(c for n, c in call_count.items() if n in byname)
    unique_sites = sum(c for n, c in call_count.items() if n in unique_names)

    # Top caller definitions: syntactic call sites in their body, counting
    # each site (not distinct callee) and without claiming resolution.
    out_count = Counter(i for i, _, _ in calls)
    top_callers = []
    for i, n in out_count.most_common(30):
        d = defs[i]
        top_callers.append({**d, "call_sites": n})

    # Top names by sites, with the number of same-name definitions in the
    # AnTT Rust corpus (0 means no local candidate, not necessarily external).
    top_callees = [
        {"name": n, "call_sites": c,
         "same_name_definitions": len(byname.get(n, ()))}
        for n, c in call_count.most_common(40)
    ]

    # Largest owner names by file spread (inherent impls only).
    top_owners_by_files = [
        {"owner": owner, "files": len(owner_files[owner]),
         "impl_blocks": owner_blocks[owner],
         "groups": dict(owner_groups[owner].most_common(5))}
        for owner in sorted(owner_files, key=lambda x: (-len(owner_files[x]), x))[:25]
    ]
    # A separate view: owners by number of inherent impl blocks.
    top_owners_by_blocks = [
        {"owner": owner, "impl_blocks": owner_blocks[owner],
         "files": len(owner_files[owner])}
        for owner in sorted(owner_blocks, key=lambda x: (-owner_blocks[x], x))[:25]
    ]

    # Used only as a transparent counterexample in the note: the unique-name
    # candidate set can be dominated by a local name that shadows a common
    # standard-library method at the receiver level.  It is not proof that
    # these call sites target the local function.
    target_names = sorted(n for n in unique_names if call_count[n] >= 100)
    unique_hubs = []
    for n in sorted(target_names, key=lambda x: (-call_count[x], x))[:25]:
        if len(byname.get(n, ())) == 1:
            d = defs[byname[n][0]]
            unique_hubs.append({"name": n, "call_sites": call_count[n],
                                "single_definition": d})

    return {
        "files": len(files),
        "definitions": len(defs),
        "calls_total": len(calls) + outside + unnamed,
        "calls_inside_function": len(calls),
        "calls_outside_function": outside,
        "calls_without_simple_name": unnamed,
        "call_forms": dict(forms.most_common()),
        "call_forms_inside_function": dict(forms_inside.most_common()),
        "by_name": {
            "definitions": len(defs),
            "distinct_names": len(byname),
            "names_with_one_definition": sum(1 for v in byname.values() if len(v) == 1),
            "names_with_multiple_definitions": sum(1 for v in byname.values() if len(v) > 1),
            "max_definitions": [
                {"name": n, "definitions": c}
                for n, c in Counter(d["name"] for d in defs).most_common(25)
            ],
            "calls_matching_some_definition": match_sites,
            "calls_with_unique_name_definition": unique_sites,
            "calls_with_no_definition_by_name": len(calls) - match_sites,
            "unique_name_definition_share_pct": round(unique_sites / len(calls) * 100, 1),
            "some_definition_share_pct": round(match_sites / len(calls) * 100, 1),
        },
        "top_callee_names": top_callees,
        "top_caller_definitions": top_callers,
        "top_unique_name_hubs_not_a_call_graph": unique_hubs,
        "impls": {
            "blocks": impl_blocks, "trait_blocks": trait_impls,
            "inherent_blocks": inherent_impls,
            "inherent_owner_names": len(owner_files),
            "top_inherent_owners_by_files": top_owners_by_files,
            "top_inherent_owners_by_blocks": top_owners_by_blocks,
        },
        "test_call_sites": sum(1 for i, _, _ in calls if defs[i]["test"]),
        "production_call_sites": sum(1 for i, _, _ in calls if not defs[i]["test"]),
        "seconds": round(time.time() - t0, 1),
    }


def main():
    t0 = datetime.now(timezone.utc)
    rust = scan_rust()
    out = {
        "schema": 1,
        "generated_at_utc": t0.isoformat(timespec="seconds"),
        "source": str(ia.SOURCE),
        "method": {
            "what": "tree-sitter-rust syntax tree of antt/**/*.rs",
            "call_name": "terminal identifier of call_expression.function; structural callee-name census",
            "resolution": "name equality against all function_item names in the same Rust corpus; NOT type/namespace/trait resolved",
            "impl_owner": "inherent impl_item type text before generic '<'; trait_impl names are counted as blocks but not as type owners",
            "limits": "a unique name is not a unique symbol; Option::is_none and a local is_none collide. No LSP/rust-analyzer and no compiler CFG.",
        },
        "rust_host": rust,
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "files": rust["files"], "definitions": rust["definitions"],
        "calls": rust["calls_total"], "inside": rust["calls_inside_function"],
        "name_match_%": rust["by_name"]["some_definition_share_pct"],
        "unique_%": rust["by_name"]["unique_name_definition_share_pct"],
        "impl_blocks": rust["impls"]["blocks"],
        "owner_names": rust["impls"]["inherent_owner_names"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
