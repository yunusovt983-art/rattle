#!/bin/sh
# Rebuild the temporary parsers used by index_ast.py.
# Network is needed on first run (pip and npm).  The snapshot is never changed.
set -eu

ROOT=$(CDPATH= cd -- "$(dirname "$0")/../../../.." && pwd)
SRC="$ROOT/reference_Language/rattle-main"
TMP="$ROOT/.tmp/rattle-ast"

mkdir -p "$TMP"
python3 -m pip install --target "$TMP/pylib" \
  'tree-sitter==0.26.1' 'tree-sitter-rust==0.24.2'
npm install --prefix "$TMP" tree-sitter-cli@0.27.3 --no-audit --no-fund

rm -rf "$TMP/antt-ts"
cp -R "$SRC/antt/editors/tree-sitter" "$TMP/antt-ts"
# grammar.js resolves ../../tools/words/words.json relative to the grammar
# directory.  In the source tree that is antt/tools; reproduce the same
# relative layout under .tmp.
mkdir -p "$TMP/../tools/words"
cp "$SRC/antt/tools/words/words.json" "$TMP/../tools/words/words.json"

cd "$TMP/antt-ts"
../node_modules/.bin/tree-sitter generate
case "$(uname -s)" in
  Darwin) LIB="$TMP/libantt.dylib" ;;
  *) LIB="$TMP/libantt.so" ;;
esac
../node_modules/.bin/tree-sitter build -o "$LIB"
echo "Built $LIB. Now run:"
echo "  PYTHONPATH=.tmp/rattle-ast/pylib python3 Language/rattle/.workflow/rattle-architecture/index_ast.py"
