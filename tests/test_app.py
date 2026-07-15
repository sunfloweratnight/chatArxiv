"""Tests for the TUI app module — instantiation, CSS validity, screen structure."""


from tui.app import ArxivTUI, FeedScreen, DetailScreen, main
from tui.fetcher import Paper


def make_paper(**kwargs) -> Paper:
    """Helper to create a Paper with sensible defaults."""
    defaults = {
        "title": "Test Paper Title",
        "authors": ["Author One"],
        "summary": "A test summary.",
        "published": "2026-05-01T00:00:00",
        "categories": ["cs.AI"],
        "pdf_url": "https://arxiv.org/pdf/2605.00001",
        "arxiv_id": "http://arxiv.org/abs/2605.00001",
        "short_id": "2605.00001",
    }
    defaults.update(kwargs)
    return Paper(**defaults)


class TestArxivTUI:
    """Tests for the main ArxivTUI application."""

    def test_instantiate(self):
        """App should be instantiable without error."""
        app = ArxivTUI()
        assert app is not None
        assert app.TITLE == "chatArxiv"

    def test_css_parses(self):
        """App CSS should parse without errors."""
        app = ArxivTUI()
        css = app.CSS
        assert css is not None
        assert len(css) > 0
        # Verify key selectors are present
        assert "#paper-list" in css
        assert "#detail-body" in css
        assert "#loading" in css

    def test_no_can_focus_in_css(self):
        """CSS should NOT contain can-focus (not a valid CSS property in Textual)."""
        app = ArxivTUI()
        assert "can-focus" not in app.CSS
        assert "can_focus" not in app.CSS


class TestFeedScreen:
    """Tests for FeedScreen."""

    def test_instantiate(self):
        """FeedScreen should be instantiable."""
        screen = FeedScreen()
        assert screen is not None

    def test_bindings_exist(self):
        """FeedScreen should have expected key bindings."""
        screen = FeedScreen()
        binding_keys = {b.key for b in screen.BINDINGS}
        assert "q" in binding_keys
        assert "r" in binding_keys

    def test_has_action_methods(self):
        """FeedScreen should have action methods for its bindings."""
        screen = FeedScreen()
        assert hasattr(screen, "action_quit_app")
        assert hasattr(screen, "action_refresh")


class TestDetailScreen:
    """Tests for DetailScreen."""

    def test_instantiate(self):
        """DetailScreen should be instantiable with a Paper."""
        paper = make_paper()
        screen = DetailScreen(paper)
        assert screen.paper is paper

    def test_bindings_exist(self):
        """DetailScreen should have expected key bindings."""
        paper = make_paper()
        screen = DetailScreen(paper)
        binding_keys = {b.key for b in screen.BINDINGS}
        assert "escape" in binding_keys
        assert "q" in binding_keys

    def test_has_action_methods(self):
        """DetailScreen should have action methods for its bindings."""
        paper = make_paper()
        screen = DetailScreen(paper)
        assert hasattr(screen, "action_go_back")


class TestEntryPoint:
    """Tests for the main() entry point."""

    def test_main_function_exists(self):
        """main() should be callable."""
        assert callable(main)
