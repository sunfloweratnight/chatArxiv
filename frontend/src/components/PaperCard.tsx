import type { Paper } from '../types';
import { getGroupColor } from '../types';

interface PaperCardProps {
  paper: Paper;
  index: number;
  onSelect: (paper: Paper) => void;
}

function formatDate(iso: string): string {
  if (!iso) return '?';
  try {
    const d = new Date(iso);
    return d.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
  } catch {
    return iso.slice(0, 10);
  }
}

export default function PaperCard({ paper, index, onSelect }: PaperCardProps) {
  const authors =
    paper.authors.length > 3
      ? paper.authors.slice(0, 3).join(', ') + ' et al.'
      : paper.authors.join(', ');

  return (
    <button
      onClick={() => onSelect(paper)}
      className="w-full text-left p-4 border-b border-[var(--color-border)]
                 bg-[var(--color-card-bg)] hover:bg-[var(--color-card-hover)]
                 transition-colors animate-card-enter"
    >
      <div className="flex items-start gap-3">
        {/* Index badge */}
        <span className="text-xs font-mono text-[var(--color-text-secondary)] mt-0.5 shrink-0 w-6">
          {index}
        </span>

        <div className="min-w-0 flex-1">
          {/* Title */}
          <h3 className="text-[15px] font-semibold text-[var(--color-text-primary)] leading-snug mb-1.5 line-clamp-2">
            {paper.title}
          </h3>

          {/* Authors + date */}
          <p className="text-[13px] text-[var(--color-text-secondary)] mb-2">
            {authors} · {formatDate(paper.published)}
          </p>

          {/* Category chips */}
          <div className="flex flex-wrap gap-1.5 mb-2">
            {paper.categories.slice(0, 4).map((cat) => (
              <span
                key={cat}
                className="text-[11px] px-2 py-0.5 rounded-full font-medium"
                style={{
                  backgroundColor: getGroupColor(cat) + '18',
                  color: getGroupColor(cat),
                }}
              >
                {cat}
              </span>
            ))}
            {paper.categories.length > 4 && (
              <span className="text-[11px] text-[var(--color-text-secondary)]">
                +{paper.categories.length - 4}
              </span>
            )}
          </div>

          {/* Abstract snippet */}
          <p className="text-[13px] text-[var(--color-text-secondary)] leading-relaxed line-clamp-2">
            {paper.summary}
          </p>
        </div>
      </div>
    </button>
  );
}
