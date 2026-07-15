"""Shared formatting utilities."""

from datetime import datetime


def format_iso_date(iso_date: str, fmt: str = "%Y-%m-%d") -> str:
    """Format an ISO date string; returns '?' for empty input."""
    if not iso_date:
        return "?"
    try:
        dt = datetime.fromisoformat(iso_date)
        return dt.strftime(fmt)
    except (ValueError, TypeError):
        return iso_date[:10] if len(iso_date) >= 10 else iso_date
