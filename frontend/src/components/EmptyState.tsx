interface EmptyStateProps {
  onRefresh: () => void;
}

export default function EmptyState({ onRefresh }: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-20 px-4 text-center">
      <div className="text-5xl mb-4">📭</div>
      <h3 className="text-lg font-semibold text-[var(--color-text-primary)] mb-2">
        No papers found
      </h3>
      <p className="text-sm text-[var(--color-text-secondary)] mb-6 max-w-sm">
        No papers match the selected categories. Try selecting different categories
        or refreshing the feed.
      </p>
      <button
        onClick={onRefresh}
        className="px-4 py-2 rounded-full bg-[var(--color-accent)] text-white text-sm font-medium
                   hover:bg-[var(--color-accent-hover)] transition-colors"
      >
        Refresh feed
      </button>
    </div>
  );
}
