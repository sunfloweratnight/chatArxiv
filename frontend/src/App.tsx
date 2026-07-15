import { useState } from 'react';
import type { Paper } from './types';
import { usePapers } from './hooks/usePapers';
import { useTheme } from './hooks/useTheme';
import TopBar from './components/TopBar';
import Sidebar from './components/Sidebar';
import Timeline from './components/Timeline';
import DetailPanel from './components/DetailPanel';

export default function App() {
  const {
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
  } = usePapers();

  const { dark, toggle: toggleTheme } = useTheme();
  const [detailPaper, setDetailPaper] = useState<Paper | null>(null);

  return (
    <div className="h-screen flex flex-col overflow-hidden bg-[var(--color-feed-bg)]">
      <TopBar
        total={total}
        cacheTotal={cacheTotal}
        lastUpdated={lastUpdated}
        searchQuery={searchQuery}
        onSearchChange={setSearchQuery}
        refreshing={refreshing}
        dark={dark}
        onRefresh={refresh}
        onToggleSidebar={toggleSidebar}
        onToggleTheme={toggleTheme}
      />

      <div className="flex flex-1 min-h-0">
        <Sidebar
          categories={categories}
          selected={selected}
          stats={stats}
          collapsed={!sidebarOpen}
          onToggle={toggleCategory}
          onToggleGroup={toggleGroup}
          onToggleCollapse={toggleSidebar}
        />

        <main className="flex-1 min-w-0 overflow-y-auto overscroll-contain">
          {searchQuery && !loading && (
            <div className="max-w-3xl mx-auto px-4 py-2 text-[12px] text-[var(--color-text-secondary)]">
              {total} result{total !== 1 ? 's' : ''} for &ldquo;{searchQuery}&rdquo;
            </div>
          )}
          <Timeline
            papers={papers}
            loading={loading}
            loadingMore={loadingMore}
            liveFetching={liveFetching}
            hasMore={hasMore}
            error={error}
            onLoadMore={loadMore}
            onSelectPaper={setDetailPaper}
            onRefresh={refresh}
          />
        </main>
      </div>

      <DetailPanel
        paper={detailPaper}
        onClose={() => setDetailPaper(null)}
      />
    </div>
  );
}
