import { useEffect, useState } from 'react';
import type { Paper } from '../types';
import { getGroupColor } from '../types';
import { formatDate } from '../utils/formatDate';
import ChatPanel from './ChatPanel';

type Tab = 'abstract' | 'pdf' | 'ask';

interface DetailPanelProps {
  paper: Paper | null;
  onClose: () => void;
}

export default function DetailPanel({ paper, onClose }: DetailPanelProps) {
  const [tab, setTab] = useState<Tab>('abstract');

  useEffect(() => {
    if (!paper) return;
    setTab('abstract');
    const handler = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    document.addEventListener('keydown', handler);
    return () => document.removeEventListener('keydown', handler);
  }, [paper, onClose]);

  if (!paper) return null;

  const pdfUrl = `/api/pdf/${paper.short_id}`;

  const tabs: { id: Tab; label: string; icon: string }[] = [
    { id: 'abstract', label: 'Abstract', icon: '📄' },
    { id: 'pdf', label: 'PDF', icon: '📑' },
    { id: 'ask', label: 'Ask', icon: '💬' },
  ];

  return (
    <>
      <div
        className="fixed inset-0 bg-black/40 z-40 transition-opacity backdrop-blur-sm"
        onClick={onClose}
      />

      <aside
        className={`fixed right-0 top-0 h-full bg-[var(--color-card-bg)] shadow-2xl z-50
                    flex flex-col animate-slide-in-right transition-all duration-200
                    ${tab === 'pdf' ? 'w-full max-w-4xl' : 'w-full max-w-lg'}`}
      >
        {/* Header */}
        <div className="shrink-0 border-b border-[var(--color-border)] px-5 py-3">
          <div className="flex items-center gap-3 mb-3">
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
            <h2 className="text-[15px] font-semibold text-[var(--color-text-primary)] truncate flex-1">
              {paper.title}
            </h2>
          </div>

          {/* Tabs */}
          <div className="flex gap-1 bg-[var(--color-feed-bg)] rounded-full p-1">
            {tabs.map((t) => (
              <button
                key={t.id}
                onClick={() => setTab(t.id)}
                className={`flex-1 flex items-center justify-center gap-1.5 py-1.5 px-3 rounded-full
                            text-[13px] font-medium transition-all
                            ${tab === t.id
                              ? 'bg-[var(--color-card-bg)] text-[var(--color-text-primary)] shadow-sm'
                              : 'text-[var(--color-text-secondary)] hover:text-[var(--color-text-primary)]'
                            }`}
              >
                <span>{t.icon}</span>
                {t.label}
              </button>
            ))}
          </div>
        </div>

        {/* Tab content */}
        <div className="flex-1 overflow-hidden">
          {tab === 'abstract' && (
            <div className="h-full overflow-y-auto px-5 py-4">
              <div className="mb-4">
                <h4 className="text-[11px] font-semibold uppercase tracking-wide text-[var(--color-text-secondary)] mb-1.5">
                  Authors
                </h4>
                <p className="text-[14px] text-[var(--color-text-primary)]">
                  {paper.authors.join(', ')}
                </p>
              </div>

              <div className="grid grid-cols-2 gap-3 mb-4">
                <div>
                  <h4 className="text-[11px] font-semibold uppercase tracking-wide text-[var(--color-text-secondary)] mb-1">
                    Submitted
                  </h4>
                  <p className="text-[14px] text-[var(--color-text-primary)]">
                    {formatDate(paper.published, 'long')}
                  </p>
                </div>
                <div>
                  <h4 className="text-[11px] font-semibold uppercase tracking-wide text-[var(--color-text-secondary)] mb-1">
                    arXiv ID
                  </h4>
                  <a
                    href={`https://arxiv.org/abs/${paper.short_id}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-[14px] font-mono text-[var(--color-accent)] hover:underline"
                  >
                    {paper.short_id}
                  </a>
                </div>
              </div>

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

              <div className="mb-6">
                <h4 className="text-[11px] font-semibold uppercase tracking-wide text-[var(--color-text-secondary)] mb-1.5">
                  Abstract
                </h4>
                <p className="text-[14px] text-[var(--color-text-primary)] leading-relaxed">
                  {paper.summary}
                </p>
              </div>

              <div className="flex gap-2">
                <button
                  onClick={() => setTab('pdf')}
                  className="inline-flex items-center gap-2 px-4 py-2 rounded-full
                             bg-[var(--color-accent)] text-white text-sm font-medium
                             hover:bg-[var(--color-accent-hover)] transition-colors"
                >
                  View PDF
                </button>
                <button
                  onClick={() => setTab('ask')}
                  className="inline-flex items-center gap-2 px-4 py-2 rounded-full
                             border border-[var(--color-border)] text-sm font-medium
                             text-[var(--color-text-primary)] hover:bg-[var(--color-card-hover)]
                             transition-colors"
                >
                  Ask about this paper
                </button>
              </div>
            </div>
          )}

          {tab === 'pdf' && (
            <div className="h-full flex flex-col">
              <div className="shrink-0 px-5 py-2 border-b border-[var(--color-border)] flex justify-between items-center">
                <span className="text-[12px] text-[var(--color-text-secondary)]">
                  Inline preview via arXiv proxy
                </span>
                <a
                  href={pdfUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-[12px] text-[var(--color-accent)] hover:underline"
                >
                  Open in new tab ↗
                </a>
              </div>
              <iframe
                src={pdfUrl}
                title={`PDF: ${paper.title}`}
                className="flex-1 w-full border-0 bg-neutral-100 dark:bg-neutral-900"
              />
            </div>
          )}

          {tab === 'ask' && (
            <div className="h-full overflow-hidden px-5 py-4">
              <ChatPanel paper={paper} />
            </div>
          )}
        </div>
      </aside>
    </>
  );
}
