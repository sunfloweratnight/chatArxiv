import { useState } from 'react';
import type { Paper } from './types';
import { usePapers } from './hooks/usePapers';
import TopBar from './components/TopBar';
import Sidebar from './components/Sidebar';
import Timeline from './components/Timeline';
import DetailPanel from './components/DetailPanel';

export default function App() {
  const {
    categories,
    selected,
    papers,
    loading,
    loadingMore,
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

  const [detailPaper, setDetailPaper] = useState<Paper | null>(null);

  return (
    <div className="min-h-screen bg-[var(--color-feed-bg)]">
      <TopBar
        total={total}
        cacheTotal={cacheTotal}
        lastUpdated={lastUpdated}
        onRefresh={refresh}
        onToggleSidebar={toggleSidebar}
      />

      <div className="flex">
        <Sidebar
          categories={categories}
          selected={selected}
          stats={stats}
          collapsed={!sidebarOpen}
          onToggle={toggleCategory}
          onToggleGroup={toggleGroup}
          onToggleCollapse={toggleSidebar}
        />

        <main className="flex-1 min-w-0">
          <Timeline
            papers={papers}
            loading={loading}
            loadingMore={loadingMore}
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
