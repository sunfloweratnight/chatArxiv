#!/usr/bin/env bash
# Pre-flight check — run before committing or after making changes.
# Catches common errors: syntax, imports, CSS, binding mismatches, tests.
set -euo pipefail

# Detect Python: prefer uv, then venv, then system
if command -v uv &>/dev/null; then
    PY="uv run python"
elif [ -f "./venv/bin/python" ]; then
    PY="./venv/bin/python"
else
    PY="python3"
fi
echo "Using: $PY"

echo "=== 1/5 py_compile (syntax) ==="
$PY -m py_compile src/core/models.py && echo "  OK"
$PY -m py_compile src/core/fetcher.py && echo "  OK"
$PY -m py_compile src/tui/app.py && echo "  OK"
$PY -m py_compile src/tui/fetcher.py && echo "  OK"
$PY -m py_compile src/tui/paper_card.py && echo "  OK"

echo "=== 2/5 import check ==="
$PY -c "from tui.app import ArxivTUI, FeedScreen, DetailScreen, main" && echo "  OK"
$PY -c "from tui.fetcher import Paper, PaperFetcher" && echo "  OK"
$PY -c "from tui.paper_card import PaperCard, NoResultsCard" && echo "  OK"

echo "=== 3/5 CSS validity ==="
$PY -c "
from tui.app import ArxivTUI
app = ArxivTUI()
css = app.CSS
for banned in ['can-focus', 'can_focus']:
    if banned in css:
        raise SystemExit(f'CSS ERROR: found banned property \"{banned}\"')
for required in ['#paper-list', '#detail-body', '#loading']:
    if required not in css:
        raise SystemExit(f'CSS ERROR: missing required selector \"{required}\"')
print('  OK')
"

echo "=== 4/5 binding validation ==="
$PY -c "
from tui.app import FeedScreen, DetailScreen
from tui.fetcher import Paper
fs = FeedScreen()
for b in fs.BINDINGS:
    action_name = f'action_{b.action}'
    if not hasattr(fs, action_name):
        raise SystemExit(f'BINDING ERROR: FeedScreen.{b.key} -> {b.action} but no {action_name}()')
paper = Paper(
    title='Test', authors=['A'], summary='S', published='2026-01-01',
    categories=['cs.AI'], pdf_url='', arxiv_id='', short_id='test'
)
ds = DetailScreen(paper)
for b in ds.BINDINGS:
    action_name = f'action_{b.action}'
    if not hasattr(ds, action_name):
        raise SystemExit(f'BINDING ERROR: DetailScreen.{b.key} -> {b.action} but no {action_name}()')
print('  OK')
"

echo "=== 5/5 pytest ==="
$PY -m pytest tests/ -q

echo ""
echo "All checks passed."
