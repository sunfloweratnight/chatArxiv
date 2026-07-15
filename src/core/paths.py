"""Project path resolution — single source for config file location."""

from pathlib import Path


def project_root() -> Path:
    """Return the repository root (parent of src/)."""
    return Path(__file__).resolve().parents[2]


def config_path() -> Path:
    """Absolute path to arxiv_categories.json at the repo root."""
    return project_root() / "arxiv_categories.json"
