"""Textual App for the arXiv paper timeline TUI."""

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.screen import Screen
from textual.widgets import Static, Header, Footer, ListView, LoadingIndicator

from tui.fetcher import PaperFetcher, Paper
from tui.paper_card import PaperCard, NoResultsCard


class FeedScreen(Screen):
    """Scrollable feed of arXiv paper cards."""

    BINDINGS = [
        Binding("q", "quit_app", "Quit", show=True),
        Binding("r", "refresh", "Refresh", show=True),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.fetcher = PaperFetcher()
        self._loading = False
        self._page_loaded = False

    def compose(self) -> ComposeResult:
        yield Header()
        yield LoadingIndicator(id="loading")
        yield ListView(id="paper-list")
        yield Footer()

    def on_mount(self) -> None:
        self.fetcher.load_categories()
        labels = [c["label"] for c in self.fetcher.categories]
        self.sub_title = " · ".join(labels) if labels else "arXiv Timeline"

        self.run_worker(self._load_papers(), exclusive=True)

    async def _load_papers(self) -> None:
        """Fetch papers from arXiv and populate the list."""
        self._loading = True
        loading = self.query_one("#loading", LoadingIndicator)
        loading.display = True
        list_view = self.query_one("#paper-list", ListView)

        try:
            papers = await self.fetcher.fetch_all()
            loading.display = False

            if not papers:
                await list_view.append(NoResultsCard())
                self._paper_count = 0
                self._page_loaded = False
                self.sub_title = "No papers found — press r to retry"
                return

            cards = [PaperCard(paper, i) for i, paper in enumerate(papers, 1)]
            await list_view.extend(cards)

            self._page_loaded = True
            labels = [c["label"] for c in self.fetcher.categories]
            self.sub_title = f"{' · '.join(labels)} — {len(papers)} papers"
            list_view.focus()
        except Exception as e:
            loading.display = False
            self.notify(f"Failed to load papers: {e}", severity="error")
            self.sub_title = "Error loading papers — press r to retry"
        finally:
            self._loading = False

    def on_list_view_highlighted(self, event: ListView.Highlighted) -> None:
        """Detect when user scrolls near the bottom and load the next page."""
        if event.item is None:
            return
        list_view = self.query_one("#paper-list", ListView)
        if list_view.index is not None and list_view.index >= len(list_view) - 5:
            self.run_worker(self._load_next_page(), exclusive=True)

    async def _load_next_page(self) -> None:
        """Load the next page of papers if available."""
        if self._loading or not self._page_loaded:
            return

        page, has_more = self.fetcher.get_page()
        if not page:
            return

        self._loading = True
        list_view = self.query_one("#paper-list", ListView)
        start_idx = len(list_view)
        cards = [PaperCard(paper, i) for i, paper in enumerate(page, start=start_idx + 1)]
        await list_view.extend(cards)

        self._loading = False
        self._page_loaded = has_more

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        """Open the detail screen for the selected paper."""
        if isinstance(event.item, PaperCard):
            self.app.push_screen(DetailScreen(event.item.paper))

    def action_quit_app(self) -> None:
        """Quit the application."""
        self.app.exit()

    def action_refresh(self) -> None:
        """Refresh the paper feed from arXiv."""
        list_view = self.query_one("#paper-list", ListView)
        list_view.clear()
        self.fetcher.reset_offset()
        self._page_loaded = False
        self.run_worker(self._load_papers(), exclusive=True)


class DetailScreen(Screen):
    """Full metadata and abstract view for a single paper."""

    BINDINGS = [
        Binding("escape", "go_back", "Back", show=True),
        Binding("q", "go_back", "Back", show=False),
    ]

    def __init__(self, paper: Paper) -> None:
        super().__init__()
        self.paper = paper

    def compose(self) -> ComposeResult:
        yield Header()
        body = VerticalScroll(
            Static(f"[bold]{self.paper.title}[/bold]", id="detail-title"),
            Static("", id="spacer-1"),
            Static(
                f"Authors:     {', '.join(self.paper.authors)}",
                id="detail-authors",
            ),
            Static(
                f"Submitted:   {self._format_date(self.paper.published)}",
                id="detail-date",
            ),
            Static(
                f"Categories:  {', '.join(self.paper.categories)}",
                id="detail-categories",
            ),
            Static(
                f"arXiv ID:    {self.paper.short_id}",
                id="detail-id",
            ),
            Static("", id="spacer-2"),
            Static("[bold underline]Abstract[/bold underline]", id="detail-abstract-header"),
            Static("", id="spacer-3"),
            Static(self.paper.summary, id="detail-abstract"),
            id="detail-body",
        )
        body.can_focus = True
        yield body
        yield Footer()

    def action_go_back(self) -> None:
        """Return to the feed screen."""
        self.app.pop_screen()

    def on_mount(self) -> None:
        short_title = self.paper.title
        if len(short_title) > 50:
            short_title = short_title[:47] + "..."
        self.sub_title = short_title
        self.query_one("#detail-body").focus()

    @staticmethod
    def _format_date(iso_date: str) -> str:
        if not iso_date:
            return "?"
        try:
            from datetime import datetime
            dt = datetime.fromisoformat(iso_date)
            return dt.strftime("%Y-%m-%d")
        except (ValueError, TypeError):
            return iso_date[:10] if len(iso_date) >= 10 else iso_date


class ArxivTUI(App):
    """Main Textual app for browsing arXiv papers in a Twitter-like feed."""

    TITLE = "chatArxiv"
    SUB_TITLE = "arXiv Paper Timeline"

    CSS = """
    Screen {
        align: center middle;
    }

    #paper-list {
        height: 1fr;
        border: none;
    }

    #paper-list > ListItem {
        padding: 1 2;
    }

    #paper-list > ListItem.-highlight {
        background: $boost;
    }

    #paper-list > ListItem > Vertical {
        height: auto;
    }

    #card-title {
        width: 100%;
    }

    #card-meta {
        width: 100%;
        color: $text-muted;
    }

    #card-summary {
        width: 100%;
        color: $text-muted;
    }

    #no-results {
        width: 100%;
        text-align: center;
        color: $text-warning;
    }

    #loading {
        dock: top;
        height: 3;
    }

    #detail-body {
        padding: 1 2;
    }

    #detail-title {
        width: 100%;
        padding-bottom: 1;
    }

    #detail-authors,
    #detail-date,
    #detail-categories,
    #detail-id {
        width: 100%;
    }

    #detail-abstract-header {
        width: 100%;
        padding-top: 1;
        padding-bottom: 1;
    }

    #detail-abstract {
        width: 100%;
    }
    """

    def on_mount(self) -> None:
        self.push_screen(FeedScreen())


def main() -> None:
    """Entry point for the arXiv TUI application."""
    app = ArxivTUI()
    app.run()


if __name__ == "__main__":
    main()
