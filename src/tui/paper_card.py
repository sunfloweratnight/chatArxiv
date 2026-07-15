"""Compact paper card widget for the feed list."""

from datetime import datetime

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Static, ListItem

from tui.fetcher import Paper


class NoResultsCard(ListItem):
    """Displayed when no papers are found."""

    def compose(self) -> ComposeResult:
        yield Static("No papers found. Press 'r' to refresh.", id="no-results")


class PaperCard(ListItem):
    """A single paper rendered as a compact card in the feed list."""

    def __init__(self, paper: Paper, index: int) -> None:
        super().__init__()
        self.paper = paper
        self.index = index

    def compose(self) -> ComposeResult:
        title_text = self.paper.title
        if len(title_text) > 80:
            title_text = title_text[:77] + "..."

        authors = ", ".join(self.paper.authors[:3])
        if len(self.paper.authors) > 3:
            authors += " et al."
        if len(authors) > 50:
            authors = authors[:47] + "..."

        date_str = self._format_date(self.paper.published)
        cats_str = " · ".join(self.paper.categories[:3])

        summary = self.paper.summary
        if len(summary) > 120:
            summary = summary[:117] + "..."

        yield Vertical(
            Static(f"[bold]#{self.index}  {title_text}[/bold]", id="card-title"),
            Static(f"[dim]{authors} · {date_str} · {cats_str}[/dim]", id="card-meta"),
            Static(summary, id="card-summary"),
            id="paper-card",
        )

    @staticmethod
    def _format_date(iso_date: str) -> str:
        """Format ISO date string to a readable short form."""
        if not iso_date:
            return "?"
        try:
            dt = datetime.fromisoformat(iso_date)
            return dt.strftime("%Y-%m-%d")
        except (ValueError, TypeError):
            return iso_date[:10] if len(iso_date) >= 10 else iso_date
