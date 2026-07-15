import type { Category } from '../types';
import { getGroupColor } from '../types';

interface SidebarProps {
  categories: Category[];
  selected: Set<string>;
  stats: Record<string, number>;
  collapsed: boolean;
  onToggle: (code: string) => void;
  onToggleGroup: (codes: string[]) => void;
  onToggleCollapse: () => void;
}

export default function Sidebar({
  categories,
  selected,
  stats,
  collapsed,
  onToggle,
  onToggleGroup,
  onToggleCollapse,
}: SidebarProps) {
  // Group categories using the configured group field from the API
  const groups: Record<string, Category[]> = {};
  for (const cat of categories) {
    const group = cat.group || 'Other';
    if (!groups[group]) groups[group] = [];
    groups[group].push(cat);
  }

  return (
    <aside
      className={`h-full flex flex-col shrink-0 overflow-hidden
                  border-r border-[var(--color-border)] bg-[var(--color-card-bg)]
                  transition-all duration-200
                  ${collapsed ? 'w-0 border-r-0' : 'w-64'}`}
    >
      {/* Pinned header */}
      <div className="shrink-0 px-4 py-3 border-b border-[var(--color-border)] flex items-center justify-between">
        <h3 className="text-[13px] font-semibold text-[var(--color-text-primary)] sidebar-label">
          Categories
        </h3>
        <button
          onClick={onToggleCollapse}
          className="p-1 rounded hover:bg-[var(--color-card-hover)] transition-colors shrink-0"
          aria-label="Collapse sidebar"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor"
               strokeWidth="2" strokeLinecap="round" className="text-[var(--color-text-secondary)]">
            <line x1="18" y1="6" x2="6" y2="12" />
            <line x1="6" y1="6" x2="18" y2="12" />
          </svg>
        </button>
      </div>

      {/* Scrollable category list — scrolls when hovered or keyboard-focused */}
      <div
        tabIndex={0}
        role="region"
        aria-label="Category filters"
        className="flex-1 min-h-0 overflow-y-auto overscroll-contain scrollbar-none
                   focus:outline-none focus-visible:ring-2 focus-visible:ring-inset
                   focus-visible:ring-[var(--color-accent)]"
      >
        <div className="py-2">
          {Object.entries(groups).map(([groupName, cats]) => {
            const groupCodes = cats.map((c) => c.code);
            const allSelected = groupCodes.every((c) => selected.has(c));

            return (
              <div key={groupName} className="mb-1">
                <button
                  onClick={() => onToggleGroup(groupCodes)}
                  className="w-full flex items-center gap-2 px-4 py-1.5 text-left
                             hover:bg-[var(--color-card-hover)] transition-colors"
                >
                  <div
                    className={`w-3.5 h-3.5 rounded border-2 flex items-center justify-center shrink-0
                                transition-colors ${allSelected ? 'border-[var(--color-accent)] bg-[var(--color-accent)]' : 'border-[var(--color-text-secondary)]'}`}
                  >
                    {allSelected && (
                      <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="white"
                           strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
                        <polyline points="20 6 9 17 4 12" />
                      </svg>
                    )}
                  </div>
                  <span className="text-[12px] font-semibold text-[var(--color-text-primary)] sidebar-label">
                    {groupName}
                  </span>
                </button>

                {cats.map((cat) => {
                  const isSelected = selected.has(cat.code);
                  const count = stats[cat.code];
                  return (
                    <button
                      key={cat.code}
                      onClick={() => onToggle(cat.code)}
                      className="w-full flex items-center gap-2 pl-10 pr-4 py-1.5 text-left
                                 hover:bg-[var(--color-card-hover)] transition-colors"
                    >
                      <span
                        className="w-2 h-2 rounded-full shrink-0"
                        style={{ backgroundColor: getGroupColor(cat.code) }}
                      />
                      <span className="text-[12px] text-[var(--color-text-primary)] truncate flex-1 sidebar-label">
                        {cat.label}
                      </span>
                      {count !== undefined && count > 0 && (
                        <span className="text-[11px] text-[var(--color-text-secondary)] tabular-nums shrink-0">
                          {count}
                        </span>
                      )}
                      <div
                        className={`w-4 h-4 rounded border-2 flex items-center justify-center shrink-0
                                    transition-colors ${isSelected ? 'border-[var(--color-accent)] bg-[var(--color-accent)]' : 'border-[var(--color-text-secondary)]'}`}
                      >
                        {isSelected && (
                          <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="white"
                               strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
                            <polyline points="20 6 9 17 4 12" />
                          </svg>
                        )}
                      </div>
                    </button>
                  );
                })}
              </div>
            );
          })}
        </div>

        {categories.length === 0 && (
          <div className="px-4 py-6 text-center text-[12px] text-[var(--color-text-secondary)] sidebar-label">
            No categories loaded
          </div>
        )}
      </div>
    </aside>
  );
}
