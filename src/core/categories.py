"""Category configuration loading (Single Responsibility)."""

import json
import logging
from pathlib import Path
from typing import List

from core.paths import config_path

logger = logging.getLogger(__name__)

DEFAULT_CATEGORIES: List[dict] = [
    {"code": "cs.AI", "label": "AI", "group": "Computer Science"},
    {"code": "cs.CL", "label": "NLP", "group": "Computer Science"},
    {"code": "cs.LG", "label": "ML", "group": "Computer Science"},
]


class CategoryRepository:
    """Loads and provides arXiv category configuration."""

    def __init__(self, path: Path | None = None):
        self._path = path or config_path()

    @property
    def path(self) -> Path:
        return self._path

    def load(self) -> List[dict]:
        """Load categories from config file, falling back to defaults."""
        if not self._path.exists():
            return list(DEFAULT_CATEGORIES)
        try:
            with open(self._path) as f:
                data = json.load(f)
            categories = data.get("categories", DEFAULT_CATEGORIES)
            if not categories:
                return list(DEFAULT_CATEGORIES)
            return categories
        except (json.JSONDecodeError, KeyError, OSError) as e:
            logger.warning("Failed to load categories from %s: %s", self._path, e)
            return list(DEFAULT_CATEGORIES)
