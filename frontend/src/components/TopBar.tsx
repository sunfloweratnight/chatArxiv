interface TopBarProps {
  total: number;
  cacheTotal: number;
  lastUpdated: string | null;
  onRefresh: () => void;
  onToggleSidebar: () => void;
}

function formatLastUpdated(iso: string | null): string {
  if (!iso) return 'never';
  try {
    const d = new Date(iso);
    const now = new Date();
    const mins = Math.floor((now.getTime() - d.getTime()) / 60000);
    if (mins < 1) return 'just now';
    if (mins < 60) return `${mins}m ago`;
    const hours = Math.floor(mins / 60);
    if (hours < 24) return `${hours}h ago`;
    return d.toLocaleDateString();
  } catch {
    return iso.slice(0, 10);
  }
}

export default function TopBar({ total, cacheTotal, lastUpdated, onRefresh, onToggleSidebar }: TopBarProps) {
  return (
    <header className="sticky top-0 z-30 bg-[var(--color-card-bg)]/80 backdrop-blur-md border-b border-[var(--color-border)]">
      <div className="max-w-3xl mx-auto px-4 h-12 flex items-center justify-between">
        {/* Left: hamburger + title */}
        <div className="flex items-center gap-3">
          <button
            onClick={onToggleSidebar}
            className="p-1.5 rounded-full hover:bg-[var(--color-card-hover)] transition-colors"
            aria-label="Toggle sidebar"
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                 strokeWidth="2" strokeLinecap="round" className="text-[var(--color-text-primary)]">
              <line x1="3" y1="6" x2="21" y2="6" />
              <line x1="3" y1="12" x2="21" y2="12" />
              <line x1="3" y1="18" x2="21" y2="18" />
            </svg>
          </button>
          <h1 className="text-[17px] font-bold text-[var(--color-text-primary)]">
            arXiv Timeline
          </h1>
        </div>

        {/* Right: stats + refresh */}
        <div className="flex items-center gap-3">
          <span className="text-[12px] text-[var(--color-text-secondary)] hidden sm:inline">
            {total} of {cacheTotal} · updated {formatLastUpdated(lastUpdated)}
          </span>
          <button
            onClick={onRefresh}
            className="p-1.5 rounded-full hover:bg-[var(--color-card-hover)] transition-colors"
            aria-label="Refresh feed"
            title="Refresh"
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                 strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"
                 className="text-[var(--color-text-primary)]">
              <polyline points="23 4 23 10 17 10" />
              <path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10" />
            </svg>
          </button>
        </div>
      </div>
    </header>
  );
}
