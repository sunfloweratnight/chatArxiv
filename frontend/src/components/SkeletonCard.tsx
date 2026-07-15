export default function SkeletonCard() {
  return (
    <div className="p-4 border-b border-[var(--color-border)] animate-pulse">
      <div className="skeleton-shimmer h-4 w-3/4 rounded mb-3" />
      <div className="skeleton-shimmer h-3 w-1/2 rounded mb-2" />
      <div className="skeleton-shimmer h-3 w-full rounded mb-1" />
      <div className="skeleton-shimmer h-3 w-5/6 rounded" />
    </div>
  );
}
