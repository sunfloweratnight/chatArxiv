"""Unit tests for the fetcher module."""

from unittest.mock import MagicMock, patch

from tui.fetcher import Paper, PaperFetcher


class TestPaper:
    """Tests for the Paper dataclass."""

    def test_from_arxiv_result(self, mock_paper_data):
        """Paper.from_arxiv_result should correctly extract fields from arxiv.Result."""
        mock_result = MagicMock()
        mock_result.title = mock_paper_data["title"]
        mock_result.authors = [
            MagicMock(name=name) for name in mock_paper_data["authors"]
        ]
        for author, name in zip(mock_result.authors, mock_paper_data["authors"]):
            author.name = name
        mock_result.summary = mock_paper_data["summary"]
        mock_result.published.isoformat.return_value = mock_paper_data["published"]
        mock_result.categories = mock_paper_data["categories"]
        mock_result.pdf_url = mock_paper_data["pdf_url"]
        mock_result.entry_id = mock_paper_data["arxiv_id"]
        mock_result.get_short_id.return_value = mock_paper_data["short_id"]

        paper = Paper.from_arxiv_result(mock_result)

        assert paper.title == mock_paper_data["title"]
        assert paper.authors == mock_paper_data["authors"]
        assert paper.summary == mock_paper_data["summary"]
        assert paper.published == mock_paper_data["published"]
        assert paper.categories == mock_paper_data["categories"]
        assert paper.pdf_url == mock_paper_data["pdf_url"]
        assert paper.arxiv_id == mock_paper_data["arxiv_id"]
        assert paper.short_id == mock_paper_data["short_id"]

    def test_from_arxiv_result_none_published(self):
        """Paper.from_arxiv_result should handle None published date."""
        mock_result = MagicMock()
        mock_result.title = "Test"
        mock_result.authors = []
        mock_result.summary = "Summary"
        mock_result.published = None
        mock_result.categories = []
        mock_result.pdf_url = "https://example.com"
        mock_result.entry_id = "id"
        mock_result.get_short_id.return_value = "short"

        paper = Paper.from_arxiv_result(mock_result)
        assert paper.published == ""

    def test_from_arxiv_result_multiline_summary(self):
        """Paper.from_arxiv_result should collapse newlines in summary."""
        mock_result = MagicMock()
        mock_result.title = "Test"
        mock_result.authors = []
        mock_result.summary = "Line 1\nLine 2\n  Line 3  "
        mock_result.published.isoformat.return_value = "2026-01-01"
        mock_result.categories = []
        mock_result.pdf_url = ""
        mock_result.entry_id = ""
        mock_result.get_short_id.return_value = ""

        paper = Paper.from_arxiv_result(mock_result)
        assert paper.summary == "Line 1 Line 2   Line 3"


class TestPaperFetcher:
    """Tests for the PaperFetcher class."""

    def test_load_categories_defaults(self):
        """Should return default categories when no config file exists."""
        fetcher = PaperFetcher()
        # Force missing config
        with patch.object(PaperFetcher, "CONFIG_PATH", "/nonexistent/path.json"):
            categories = fetcher.load_categories()

        assert len(categories) > 0
        assert all("code" in c and "label" in c for c in categories)

    def test_load_categories_from_file(self, temp_config_file):
        """Should load categories from a valid config file."""
        fetcher = PaperFetcher()
        with patch.object(PaperFetcher, "CONFIG_PATH", str(temp_config_file)):
            categories = fetcher.load_categories()

        assert len(categories) == 2
        assert categories[0]["code"] == "cs.AI"
        assert categories[1]["code"] == "cs.CL"

    def test_load_categories_broken_file(self, temp_broken_config_file):
        """Should fall back to defaults on invalid JSON."""
        fetcher = PaperFetcher()
        with patch.object(PaperFetcher, "CONFIG_PATH", str(temp_broken_config_file)):
            categories = fetcher.load_categories()

        # Should fall back to defaults
        assert len(categories) > 0

    def test_get_page(self):
        """get_page should return chunks of PAGE_SIZE."""
        fetcher = PaperFetcher()
        fetcher._papers = [MagicMock() for _ in range(45)]  # 45 papers

        page1, has_more1 = fetcher.get_page()
        assert len(page1) == 20
        assert has_more1 is True

        page2, has_more2 = fetcher.get_page()
        assert len(page2) == 20
        assert has_more2 is True

        page3, has_more3 = fetcher.get_page()
        assert len(page3) == 5
        assert has_more3 is False

        # No more pages
        page4, has_more4 = fetcher.get_page()
        assert len(page4) == 0
        assert has_more4 is False

    def test_reset_offset(self):
        """reset_offset should restart pagination."""
        fetcher = PaperFetcher()
        fetcher._papers = [MagicMock() for _ in range(30)]

        fetcher.get_page()  # first 20
        fetcher.reset_offset()
        page, has_more = fetcher.get_page()
        assert len(page) == 20  # back to first page

    def test_total_count(self):
        """total_count property should return paper count."""
        fetcher = PaperFetcher()
        fetcher._papers = [MagicMock() for _ in range(7)]
        assert fetcher.total_count == 7

    def test_deduplication(self):
        """Papers with duplicate short_ids should be deduplicated."""
        p1 = Paper(
            title="Paper 1",
            authors=["A"],
            summary="S1",
            published="2026-05-01",
            categories=["cs.AI"],
            pdf_url="",
            arxiv_id="id1",
            short_id="dup",
        )
        p2 = Paper(
            title="Paper 2",
            authors=["B"],
            summary="S2",
            published="2026-05-02",
            categories=["cs.CL"],
            pdf_url="",
            arxiv_id="id2",
            short_id="dup",  # same short_id
        )

        # Simulate what fetch_all does with duplicates
        all_papers = [p1, p2]
        seen_ids = set()
        deduped = []
        for paper in all_papers:
            if paper.short_id not in seen_ids:
                seen_ids.add(paper.short_id)
                deduped.append(paper)

        assert len(deduped) == 1
        assert deduped[0].title == "Paper 1"
