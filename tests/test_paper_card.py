"""Widget tests for paper_card module."""


from core.formatting import format_iso_date
from tests.factories import make_paper
from tui.paper_card import PaperCard, NoResultsCard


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
        """format_iso_date should return YYYY-MM-DD."""
        result = format_iso_date("2026-05-01T12:00:00")
        assert result == "2026-05-01"

    def test_format_date_empty(self):
        """format_iso_date should return '?' for empty date."""
        assert format_iso_date("") == "?"

    def test_format_date_invalid(self):
        """format_iso_date should handle malformed dates."""
        result = format_iso_date("not-a-date")
        assert result == "not-a-date"


class TestNoResultsCard:
    """Tests for NoResultsCard widget."""

    def test_create(self):
        """NoResultsCard should be creatable without error."""
        card = NoResultsCard()
        assert card is not None
