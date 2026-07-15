import { useState, useEffect, useCallback, useRef, useMemo } from 'react';
import type { Paper, Category, PapersResponse } from '../types';
import { fetchCategories, fetchPapers, refreshCache } from '../api/arxiv';

const PAGE_SIZE = 20;
const STORAGE_KEY_CATS = 'chatArxiv_selectedCategories';
const STORAGE_KEY_SIDEBAR = 'chatArxiv_sidebarOpen';

function loadSavedCats(categories: Category[]): Set<string> {
  try {
    const raw = localStorage.getItem(STORAGE_KEY_CATS);
    if (!raw) return new Set();
    const saved: string[] = JSON.parse(raw);
    const validCodes = new Set(categories.map((c) => c.code));
    const filtered = saved.filter((c) => validCodes.has(c));
    if (filtered.length > 0) return new Set(filtered);
  } catch { /* ignore */ }
  return new Set();
}

function saveCats(codes: string[]) {
  try { localStorage.setItem(STORAGE_KEY_CATS, JSON.stringify(codes)); } catch { /* ignore */ }
}

function loadSidebarState(): boolean {
  try {
    const raw = localStorage.getItem(STORAGE_KEY_SIDEBAR);
    if (raw === null) return true;
    return raw !== 'false';
  } catch { return true; }
}

function saveSidebarState(open: boolean) {
  try { localStorage.setItem(STORAGE_KEY_SIDEBAR, String(open)); } catch { /* ignore */ }
}

export function usePapers() {
  const [categories, setCategories] = useState<Category[]>([]);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [papers, setPapers] = useState<Paper[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [debouncedQuery, setDebouncedQuery] = useState('');
  const [loading, setLoading] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [hasMore, setHasMore] = useState(false);
  const [total, setTotal] = useState(0);
  const [cacheTotal, setCacheTotal] = useState(0);
  const [lastUpdated, setLastUpdated] = useState<string | null>(null);
  const [liveFetching, setLiveFetching] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(() => loadSidebarState());

  const pageRef = useRef(1);
  const fetchingRef = useRef(false);

  // Debounce search input
  useEffect(() => {
    const timer = setTimeout(() => setDebouncedQuery(searchQuery), 300);
    return () => clearTimeout(timer);
  }, [searchQuery]);

  useEffect(() => {
    fetchCategories()
      .then((cats) => {
        setCategories(cats);
        const saved = loadSavedCats(cats);
        if (saved.size > 0) {
          setSelected(saved);
        } else if (cats.length > 0) {
          setSelected(new Set(cats.map((c) => c.code)));
        }
      })
      .catch(() => setError('Failed to load categories'));
  }, []);

  const selectedRef = useRef(selected);
  selectedRef.current = selected;

  const queryRef = useRef(debouncedQuery);
  queryRef.current = debouncedQuery;

  const loadPapers = useCallback(async (page: number, append: boolean) => {
    const codes = Array.from(selectedRef.current);
    if (codes.length === 0 || fetchingRef.current) return;

    fetchingRef.current = true;
    if (page === 1) setLoading(true);
    else setLoadingMore(true);
    setError(null);

    try {
      const res: PapersResponse = await fetchPapers(
        codes,
        page,
        PAGE_SIZE,
        queryRef.current,
      );
      setPapers((prev) => (append ? [...prev, ...res.papers] : res.papers));
      setTotal(res.total);
      setHasMore(res.has_more);
      setCacheTotal(res.cache_total);
      setLastUpdated(res.last_updated);
      setLiveFetching(Boolean(res.live_fetching));
      pageRef.current = page;

      // Live fetch may return empty page while loading — retry next page
      if (append && res.papers.length === 0 && res.has_more && !res.live_fetching) {
        fetchingRef.current = false;
        setLoadingMore(false);
        loadPapers(page + 1, true);
        return;
      }
    } catch {
      setError('Failed to load papers. Is the backend running?');
    } finally {
      setLoading(false);
      setLoadingMore(false);
      fetchingRef.current = false;
    }
  }, []);

  useEffect(() => {
    if (selected.size > 0) {
      loadPapers(1, false);
    } else {
      setPapers([]);
      setTotal(0);
      setHasMore(false);
    }
  }, [selected, debouncedQuery, loadPapers]);

  const loadMore = useCallback(() => {
    if (hasMore && !fetchingRef.current && !loading && !loadingMore) {
      loadPapers(pageRef.current + 1, true);
    }
  }, [hasMore, loading, loadingMore, loadPapers]);

  const toggleCategory = useCallback((code: string) => {
    setSelected((prev) => {
      const next = new Set(prev);
      if (next.has(code)) {
        if (next.size > 1) next.delete(code);
      } else {
        next.add(code);
      }
      saveCats(Array.from(next));
      return next;
    });
  }, []);

  const toggleGroup = useCallback((codes: string[]) => {
    setSelected((prev) => {
      const next = new Set(prev);
      const allSelected = codes.every((c) => next.has(c));
      if (allSelected) {
        for (const c of codes) {
          if (next.size > 1) next.delete(c);
        }
      } else {
        for (const c of codes) next.add(c);
      }
      saveCats(Array.from(next));
      return next;
    });
  }, []);

  const toggleSidebar = useCallback(() => {
    setSidebarOpen((prev) => {
      const next = !prev;
      saveSidebarState(next);
      return next;
    });
  }, []);

  const refresh = useCallback(async () => {
    setRefreshing(true);
    setError(null);
    try {
      await refreshCache();
      const cats = await fetchCategories();
      setCategories(cats);
      await loadPapers(1, false);
    } catch {
      setError('Failed to refresh from arXiv');
    } finally {
      setRefreshing(false);
    }
  }, [loadPapers]);

  const stats = useMemo(() => {
    const counts: Record<string, number> = {};
    for (const cat of categories) {
      if (cat.count !== undefined && cat.count > 0) {
        counts[cat.code] = cat.count;
      }
    }
    return counts;
  }, [categories]);

  return {
    categories,
    selected,
    papers,
    searchQuery,
    setSearchQuery,
    loading,
    loadingMore,
    liveFetching,
    refreshing,
    error,
    hasMore,
    total,
    cacheTotal,
    lastUpdated,
    stats,
    sidebarOpen,
    toggleCategory,
    toggleGroup,
    toggleSidebar,
    loadMore,
    refresh,
  };
}
