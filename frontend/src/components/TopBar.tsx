interface TopBarProps {
  total: number;
  cacheTotal: number;
  lastUpdated: string | null;
  searchQuery: string;
  onSearchChange: (q: string) => void;
  refreshing: boolean;
  dark: boolean;
  onRefresh: () => void;
  onToggleSidebar: () => void;
  onToggleTheme: () => void;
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

export default function TopBar({
  total,
  cacheTotal,
  lastUpdated,
  searchQuery,
  onSearchChange,
  refreshing,
  dark,
  onRefresh,
  onToggleSidebar,
  onToggleTheme,
}: TopBarProps) {
  return (
    <header className="sticky top-0 z-30 bg-[var(--color-card-bg)]/80 backdrop-blur-md border-b border-[var(--color-border)]">
      <div className="max-w-5xl mx-auto px-4 h-12 flex items-center gap-3">
        {/* Left: hamburger + title */}
        <div className="flex items-center gap-2 shrink-0">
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
          <h1 className="text-[17px] font-bold text-[var(--color-text-primary)] hidden sm:block">
            chatArxiv
          </h1>
        </div>

        {/* Center: search */}
        <div className="flex-1 relative max-w-md mx-auto">
          <svg
            width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor"
            strokeWidth="2" strokeLinecap="round"
            className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--color-text-secondary)] pointer-events-none"
          >
            <circle cx="11" cy="11" r="8" />
            <line x1="21" y1="21" x2="16.65" y2="16.65" />
          </svg>
          <input
            type="search"
            value={searchQuery}
            onChange={(e) => onSearchChange(e.target.value)}
            placeholder="Search papers..."
            className="w-full text-[13px] pl-9 pr-3 py-1.5 rounded-full
                       bg-[var(--color-feed-bg)] border border-[var(--color-border)]
                       text-[var(--color-text-primary)] placeholder:text-[var(--color-text-secondary)]
                       focus:outline-none focus:border-[var(--color-accent)] transition-colors"
          />
          {searchQuery && (
            <button
              onClick={() => onSearchChange('')}
              className="absolute right-2 top-1/2 -translate-y-1/2 p-0.5 rounded-full
                         hover:bg-[var(--color-card-hover)] text-[var(--color-text-secondary)]"
              aria-label="Clear search"
            >
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" />
              </svg>
            </button>
          )}
        </div>

        {/* Right: stats + actions */}
        <div className="flex items-center gap-1.5 shrink-0">
          <span className="text-[11px] text-[var(--color-text-secondary)] hidden lg:inline tabular-nums">
            {total} / {cacheTotal} · {formatLastUpdated(lastUpdated)}
          </span>

          <button
            onClick={onToggleTheme}
            className="p-1.5 rounded-full hover:bg-[var(--color-card-hover)] transition-colors"
            aria-label="Toggle dark mode"
            title={dark ? 'Light mode' : 'Dark mode'}
          >
            {dark ? (
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                   strokeWidth="2" className="text-[var(--color-text-primary)]">
                <circle cx="12" cy="12" r="5" />
                <line x1="12" y1="1" x2="12" y2="3" /><line x1="12" y1="21" x2="12" y2="23" />
                <line x1="4.22" y1="4.22" x2="5.64" y2="5.64" /><line x1="18.36" y1="18.36" x2="19.78" y2="19.78" />
                <line x1="1" y1="12" x2="3" y2="12" /><line x1="21" y1="12" x2="23" y2="12" />
                <line x1="4.22" y1="19.78" x2="5.64" y2="18.36" /><line x1="18.36" y1="5.64" x2="19.78" y2="4.22" />
              </svg>
            ) : (
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                   strokeWidth="2" className="text-[var(--color-text-primary)]">
                <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z" />
              </svg>
            )}
          </button>

          <button
            onClick={onRefresh}
            disabled={refreshing}
            className="p-1.5 rounded-full hover:bg-[var(--color-card-hover)] transition-colors disabled:opacity-50"
            aria-label="Refresh feed"
            title="Refresh from arXiv"
          >
            <svg
              width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor"
              strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"
              className={`text-[var(--color-text-primary)] ${refreshing ? 'animate-spin' : ''}`}
            >
              <polyline points="23 4 23 10 17 10" />
              <path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10" />
            </svg>
          </button>
        </div>
      </div>
    </header>
  );
}
