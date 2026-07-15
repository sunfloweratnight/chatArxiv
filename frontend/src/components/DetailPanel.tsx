import { useEffect } from 'react';
import type { Paper } from '../types';
import { getGroupColor } from '../types';

interface DetailPanelProps {
  paper: Paper | null;
  onClose: () => void;
}

function formatDate(iso: string): string {
  if (!iso) return 'Unknown';
  try {
    const d = new Date(iso);
    return d.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
  } catch {
    return iso.slice(0, 10);
  }
}

export default function DetailPanel({ paper, onClose }: DetailPanelProps) {
  // Close on Escape key
  useEffect(() => {
    if (!paper) return;
    const handler = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    document.addEventListener('keydown', handler);
    return () => document.removeEventListener('keydown', handler);
  }, [paper, onClose]);

  if (!paper) return null;

  return (
    <>
      {/* Backdrop */}
      <div
        className="fixed inset-0 bg-black/30 z-40 transition-opacity"
        onClick={onClose}
      />

      {/* Panel */}
      <aside className="fixed right-0 top-0 h-full w-full max-w-lg bg-[var(--color-card-bg)]
                        shadow-2xl z-50 overflow-y-auto animate-slide-in-right">
        {/* Header */}
        <div className="sticky top-0 bg-[var(--color-card-bg)]/90 backdrop-blur-md
                        border-b border-[var(--color-border)] px-5 py-3 flex items-center gap-3">
          <button
            onClick={onClose}
            className="p-1.5 rounded-full hover:bg-[var(--color-card-hover)] transition-colors"
            aria-label="Close detail"
          >
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                 strokeWidth="2" strokeLinecap="round" className="text-[var(--color-text-primary)]">
              <line x1="18" y1="6" x2="6" y2="18" />
              <line x1="6" y1="6" x2="18" y2="18" />
            </svg>
          </button>
          <h2 className="text-[15px] font-semibold text-[var(--color-text-primary)] truncate">
            Paper Details
          </h2>
        </div>

        {/* Content */}
        <div className="px-5 py-4">
          {/* Title */}
          <h3 className="text-xl font-bold text-[var(--color-text-primary)] leading-tight mb-4">
            {paper.title}
          </h3>

          {/* Authors */}
          <div className="mb-4">
            <h4 className="text-[11px] font-semibold uppercase tracking-wide text-[var(--color-text-secondary)] mb-1.5">
              Authors
            </h4>
            <p className="text-[14px] text-[var(--color-text-primary)]">
              {paper.authors.join(', ')}
            </p>
          </div>

          {/* Metadata grid */}
          <div className="grid grid-cols-2 gap-3 mb-4">
            <div>
              <h4 className="text-[11px] font-semibold uppercase tracking-wide text-[var(--color-text-secondary)] mb-1">
                Submitted
              </h4>
              <p className="text-[14px] text-[var(--color-text-primary)]">
                {formatDate(paper.published)}
              </p>
            </div>
            <div>
              <h4 className="text-[11px] font-semibold uppercase tracking-wide text-[var(--color-text-secondary)] mb-1">
                arXiv ID
              </h4>
              <p className="text-[14px] font-mono text-[var(--color-accent)]">
                {paper.short_id}
              </p>
            </div>
          </div>

          {/* Categories */}
          <div className="mb-4">
            <h4 className="text-[11px] font-semibold uppercase tracking-wide text-[var(--color-text-secondary)] mb-1.5">
              Categories
            </h4>
            <div className="flex flex-wrap gap-1.5">
              {paper.categories.map((cat) => (
                <span
                  key={cat}
                  className="text-[12px] px-2.5 py-0.5 rounded-full font-medium"
                  style={{
                    backgroundColor: getGroupColor(cat) + '18',
                    color: getGroupColor(cat),
                  }}
                >
                  {cat}
                </span>
              ))}
            </div>
          </div>

          {/* Abstract */}
          <div className="mb-6">
            <h4 className="text-[11px] font-semibold uppercase tracking-wide text-[var(--color-text-secondary)] mb-1.5">
              Abstract
            </h4>
            <p className="text-[14px] text-[var(--color-text-primary)] leading-relaxed">
              {paper.summary}
            </p>
          </div>

          {/* PDF Link */}
          <a
            href={paper.pdf_url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-full
                       bg-[var(--color-accent)] text-white text-sm font-medium
                       hover:bg-[var(--color-accent-hover)] transition-colors"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                 strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
              <polyline points="14 2 14 8 20 8" />
              <line x1="16" y1="13" x2="8" y2="13" />
              <line x1="16" y1="17" x2="8" y2="17" />
            </svg>
            View PDF
          </a>
        </div>
      </aside>
    </>
  );
}
