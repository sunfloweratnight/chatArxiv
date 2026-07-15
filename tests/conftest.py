"""Shared test fixtures for the arXiv TUI test suite."""

import json
import os
import tempfile
from pathlib import Path

import pytest

# Set test environment before importing app modules
os.environ["ARXIV_TUI_TEST"] = "1"


@pytest.fixture
def mock_paper_data():
    """Return a dict with valid arXiv paper data for constructing Paper objects."""
    return {
        "title": "Test Paper: A Novel Approach to Testing",
        "authors": ["Alice Researcher", "Bob Scientist", "Carol Engineer"],
        "summary": "This is a test abstract. It describes a novel approach.",
        "published": "2026-05-01T00:00:00",
        "categories": ["cs.AI", "cs.LG"],
        "pdf_url": "https://arxiv.org/pdf/2605.00001",
        "arxiv_id": "http://arxiv.org/abs/2605.00001v1",
        "short_id": "2605.00001",
    }


@pytest.fixture
def sample_categories_json():
    """Return a valid arxiv_categories.json content."""
    return {
        "categories": [
            {"code": "cs.AI", "label": "Artificial Intelligence"},
            {"code": "cs.CL", "label": "NLP"},
        ]
    }


@pytest.fixture
def temp_config_file(sample_categories_json):
    """Create a temporary arxiv_categories.json and return its path."""
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False
    ) as f:
        json.dump(sample_categories_json, f)
        return Path(f.name)


@pytest.fixture
def temp_broken_config_file():
    """Create a temporary invalid JSON file."""
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False
    ) as f:
        f.write("{ this is not valid json }")
        return Path(f.name)
