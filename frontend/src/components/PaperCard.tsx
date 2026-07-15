import type { Paper } from '../types';
import { getGroupColor } from '../types';
import { formatDate } from '../utils/formatDate';
import { useEli5 } from '../hooks/useEli5';

interface PaperCardProps {
  paper: Paper;
  index: number;
  onSelect: (paper: Paper) => void;
}

export default function PaperCard({ paper, index, onSelect }: PaperCardProps) {
  const { eli5, loading: eli5Loading, source, ref } = useEli5(paper.short_id);

  const authors =
    paper.authors.length > 3
      ? paper.authors.slice(0, 3).join(', ') + ' et al.'
      : paper.authors.join(', ');

  return (
    <div ref={ref}>
      <button
        onClick={() => onSelect(paper)}
        className="w-full text-left p-4 border-b border-[var(--color-border)]
                   bg-[var(--color-card-bg)] hover:bg-[var(--color-card-hover)]
                   transition-colors animate-card-enter"
      >
        <div className="flex items-start gap-3">
          <span className="text-xs font-mono text-[var(--color-text-secondary)] mt-0.5 shrink-0 w-6">
            {index}
          </span>

          <div className="min-w-0 flex-1">
            <h3 className="text-[15px] font-semibold text-[var(--color-text-primary)] leading-snug mb-1.5 line-clamp-2">
              {paper.title}
            </h3>

            <p className="text-[13px] text-[var(--color-text-secondary)] mb-2">
              {authors} · {formatDate(paper.published)}
            </p>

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

            {/* ELI5 hook — plain-language preview */}
            <div className="text-[13px] leading-relaxed line-clamp-3">
              {eli5Loading && (
                <span className="text-[var(--color-text-secondary)] italic animate-pulse">
                  Simplifying abstract...
                </span>
              )}
              {!eli5Loading && eli5 && (
                <p className="text-[var(--color-text-primary)]">
                  <span className="text-[var(--color-accent)] font-medium mr-1">ELI5</span>
                  {eli5}
                  {source === 'demo' && (
                    <span className="text-[10px] text-[var(--color-text-secondary)] ml-1">(demo)</span>
                  )}
                </p>
              )}
              {!eli5Loading && !eli5 && (
                <p className="text-[var(--color-text-secondary)] line-clamp-2">
                  {paper.summary}
                </p>
              )}
            </div>
          </div>
        </div>
      </button>
    </div>
  );
}
