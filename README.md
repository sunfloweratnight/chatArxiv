# arXiv Paper Timeline TUI

A terminal-based arXiv paper browser with a Twitter-like timeline interface.

Browse recent papers from your favorite arXiv categories in a scrollable feed. Expand any paper to read the full abstract.

## Features

- Scrollable paper feed with compact cards (title, authors, date, categories, abstract snippet)
- Detail view with full metadata and abstract
- Infinite scroll — loads more papers as you browse
- Configurable categories via `arxiv_categories.json`
- Keyboard-driven navigation

## Quick Start

```bash
# Install dependencies
uv sync

# Run
uv run arxiv-tui
```

Or with `pip`:

```bash
pip install .
arxiv-tui
```

You can also run directly:

```bash
uv run python run.py
```

## Configuration

Edit `arxiv_categories.json` to customize which arXiv categories appear in your timeline:

```json
{
  "categories": [
    {"code": "cs.AI", "label": "AI"},
    {"code": "cs.CL", "label": "NLP"},
    {"code": "cs.CV", "label": "Computer Vision"},
    {"code": "cs.LG", "label": "Machine Learning"}
  ]
}
```

## Keybindings

| Feed Screen | Detail Screen |
|---|---|
| `↑` / `↓` — navigate cards | `↑` / `↓` — scroll abstract |
| `Enter` — open detail view | `Esc` / `q` — back to feed |
| `q` — quit app | |
| `r` — refresh feed | |

## Development

```bash
uv sync --group dev   # install dev deps (pytest, ruff)
uv run pytest         # run tests
uv run ruff check .   # lint
```
