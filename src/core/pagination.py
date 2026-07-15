"""Pagination utilities — pure functions and stateful paginator."""

from typing import List, Tuple, TypeVar

T = TypeVar("T")


def paginate(items: List[T], page: int = 1, page_size: int = 20) -> dict:
    """Return a paginated slice of *items* with metadata."""
    total = len(items)
    start = (page - 1) * page_size
    end = start + page_size
    return {
        "items": items[start:end],
        "total": total,
        "page": page,
        "page_size": page_size,
        "has_more": end < total,
    }


class Paginator:
    """Stateful cursor-based pagination over an in-memory list."""

    def __init__(self, page_size: int = 20):
        self.page_size = page_size
        self._items: List[T] = []
        self._offset: int = 0

    def reset(self, items: List[T]) -> None:
        self._items = items
        self._offset = 0

    def next_page(self) -> Tuple[List[T], bool]:
        """Return the next page and whether more pages remain."""
        start = self._offset
        end = min(start + self.page_size, len(self._items))
        self._offset = end
        has_more = end < len(self._items)
        return self._items[start:end], has_more

    def rewind(self) -> None:
        self._offset = 0

    @property
    def total(self) -> int:
        return len(self._items)
