"""Widget tests for paper_card module."""


from tui.fetcher import Paper
from tui.paper_card import PaperCard, NoResultsCard


def make_paper(**kwargs) -> Paper:
    """Helper to create a Paper with sensible defaults."""
    defaults = {
        "title": "Test Paper Title",
        "authors": ["Author One", "Author Two"],
        "summary": "A test summary for the paper.",
        "published": "2026-05-01T00:00:00",
        "categories": ["cs.AI"],
        "pdf_url": "https://arxiv.org/pdf/2605.00001",
        "arxiv_id": "http://arxiv.org/abs/2605.00001",
        "short_id": "2605.00001",
    }
    defaults.update(kwargs)
    return Paper(**defaults)


class TestPaperCard:
    """Tests for PaperCard widget."""

    def test_create_valid(self):
        """PaperCard should be creatable without error."""
        paper = make_paper()
        card = PaperCard(paper, index=1)
        assert card.paper is paper
        assert card.index == 1

    def test_create_long_title(self):
        """PaperCard should handle very long titles."""
        paper = make_paper(title="A" * 200)
        card = PaperCard(paper, index=1)
        assert card.paper.title == "A" * 200

    def test_create_many_authors(self):
        """PaperCard should handle many authors."""
        paper = make_paper(authors=["Author " + str(i) for i in range(20)])
        card = PaperCard(paper, index=1)
        assert len(card.paper.authors) == 20

    def test_create_missing_date(self):
        """PaperCard should handle empty published date."""
        paper = make_paper(published="")
        card = PaperCard(paper, index=1)
        assert card.paper.published == ""

    def test_format_date_valid(self):
        """_format_date should return YYYY-MM-DD."""
        result = PaperCard._format_date("2026-05-01T12:00:00")
        assert result == "2026-05-01"

    def test_format_date_empty(self):
        """_format_date should return '?' for empty date."""
        assert PaperCard._format_date("") == "?"
        assert PaperCard._format_date(None) == "?"

    def test_format_date_invalid(self):
        """_format_date should handle malformed dates."""
        result = PaperCard._format_date("not-a-date")
        assert result == "not-a-date"  # returns original


class TestNoResultsCard:
    """Tests for NoResultsCard widget."""

    def test_create(self):
        """NoResultsCard should be creatable without error."""
        card = NoResultsCard()
        assert card is not None
