import { useEffect, useRef, useCallback } from 'react';
import type { Paper } from '../types';
import PaperCard from './PaperCard';
import SkeletonCard from './SkeletonCard';
import EmptyState from './EmptyState';

interface TimelineProps {
  papers: Paper[];
  loading: boolean;
  loadingMore: boolean;
  liveFetching: boolean;
  hasMore: boolean;
  error: string | null;
  onLoadMore: () => void;
  onSelectPaper: (paper: Paper) => void;
  onRefresh: () => void;
}

export default function Timeline({
  papers,
  loading,
  loadingMore,
  liveFetching,
  hasMore,
  error,
  onLoadMore,
  onSelectPaper,
  onRefresh,
}: TimelineProps) {
  const sentinelRef = useRef<HTMLDivElement>(null);

  // Intersection Observer for infinite scroll
  const handleObserver = useCallback(
    (entries: IntersectionObserverEntry[]) => {
      const [entry] = entries;
      if (entry.isIntersecting && hasMore && !loading && !loadingMore) {
        onLoadMore();
      }
    },
    [hasMore, loading, loadingMore, onLoadMore],
  );

  useEffect(() => {
    const el = sentinelRef.current;
    if (!el) return;

    const observer = new IntersectionObserver(handleObserver, {
      rootMargin: '200px',
    });
    observer.observe(el);

    return () => observer.disconnect();
  }, [handleObserver]);

  // Initial loading state
  if (loading && papers.length === 0) {
    return (
      <div className="max-w-3xl mx-auto">
        {Array.from({ length: 6 }).map((_, i) => (
          <SkeletonCard key={i} />
        ))}
      </div>
    );
  }

  // Error state
  if (error && papers.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-20 px-4 text-center">
        <div className="text-5xl mb-4">⚠️</div>
        <h3 className="text-lg font-semibold text-[var(--color-text-primary)] mb-2">
          Something went wrong
        </h3>
        <p className="text-sm text-[var(--color-text-secondary)] mb-6">{error}</p>
        <button
          onClick={onRefresh}
          className="px-4 py-2 rounded-full bg-[var(--color-accent)] text-white text-sm font-medium
                     hover:bg-[var(--color-accent-hover)] transition-colors"
        >
          Try again
        </button>
      </div>
    );
  }

  // Empty state
  if (!loading && papers.length === 0) {
    return <EmptyState onRefresh={onRefresh} />;
  }

  return (
    <div className="max-w-3xl mx-auto">
      {papers.map((paper, i) => (
        <PaperCard key={paper.short_id} paper={paper} index={i + 1} onSelect={onSelectPaper} />
      ))}

      {/* Loading more indicator */}
      {loadingMore && (
        <div className="py-4 text-center text-[12px] text-[var(--color-text-secondary)]">
          {liveFetching ? 'Fetching older papers from arXiv...' : 'Loading more...'}
        </div>
      )}
      {loadingMore && (
        <div>
          {Array.from({ length: liveFetching ? 1 : 3 }).map((_, i) => (
            <SkeletonCard key={`more-${i}`} />
          ))}
        </div>
      )}

      {/* Infinite scroll sentinel */}
      <div ref={sentinelRef} className="h-1" />

      {/* End of feed */}
      {!hasMore && papers.length > 0 && (
        <div className="py-8 text-center text-[13px] text-[var(--color-text-secondary)]">
          You've reached the end of the feed.
        </div>
      )}
    </div>
  );
}
