import { useState, useRef, useEffect } from 'react';
import type { Paper } from '../types';
import { askAboutPaper } from '../api/arxiv';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  source?: string;
}

interface ChatPanelProps {
  paper: Paper;
}

const SUGGESTIONS = [
  'What is the main contribution?',
  'What method do they use?',
  'What problem does this solve?',
];

export default function ChatPanel({ paper }: ChatPanelProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setMessages([]);
    setInput('');
  }, [paper.short_id]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const send = async (question: string) => {
    const q = question.trim();
    if (!q || loading) return;

    setMessages((prev) => [...prev, { role: 'user', content: q }]);
    setInput('');
    setLoading(true);

    try {
      const res = await askAboutPaper(paper.short_id, q);
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: res.answer, source: res.source },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: 'Sorry, something went wrong. Is the backend running?' },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-[calc(100vh-180px)] min-h-[320px]">
      {/* Messages */}
      <div className="flex-1 overflow-y-auto space-y-3 pr-1">
        {messages.length === 0 && (
          <div className="text-center py-6">
            <div className="text-3xl mb-3">💬</div>
            <p className="text-[13px] text-[var(--color-text-secondary)] mb-4">
              Ask anything about this paper
            </p>
            <div className="flex flex-wrap gap-2 justify-center">
              {SUGGESTIONS.map((s) => (
                <button
                  key={s}
                  onClick={() => send(s)}
                  className="text-[12px] px-3 py-1.5 rounded-full border border-[var(--color-border)]
                             text-[var(--color-text-secondary)] hover:bg-[var(--color-card-hover)]
                             hover:text-[var(--color-text-primary)] transition-colors"
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg, i) => (
          <div
            key={i}
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[90%] rounded-2xl px-3.5 py-2.5 text-[13px] leading-relaxed whitespace-pre-wrap
                ${msg.role === 'user'
                  ? 'bg-[var(--color-accent)] text-white rounded-br-md'
                  : 'bg-[var(--color-card-hover)] text-[var(--color-text-primary)] rounded-bl-md'
                }`}
            >
              {msg.content}
              {msg.source === 'demo' && msg.role === 'assistant' && (
                <p className="text-[10px] mt-1.5 opacity-60 italic">demo mode</p>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex justify-start">
            <div className="bg-[var(--color-card-hover)] rounded-2xl rounded-bl-md px-4 py-3">
              <div className="flex gap-1">
                {[0, 1, 2].map((i) => (
                  <span
                    key={i}
                    className="w-1.5 h-1.5 rounded-full bg-[var(--color-text-secondary)] animate-bounce"
                    style={{ animationDelay: `${i * 150}ms` }}
                  />
                ))}
              </div>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <form
        onSubmit={(e) => { e.preventDefault(); send(input); }}
        className="mt-3 flex gap-2 border-t border-[var(--color-border)] pt-3"
      >
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about this paper..."
          disabled={loading}
          className="flex-1 text-[13px] px-3 py-2 rounded-full border border-[var(--color-border)]
                     bg-[var(--color-feed-bg)] text-[var(--color-text-primary)]
                     placeholder:text-[var(--color-text-secondary)]
                     focus:outline-none focus:border-[var(--color-accent)] transition-colors"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="px-4 py-2 rounded-full bg-[var(--color-accent)] text-white text-[13px] font-medium
                     hover:bg-[var(--color-accent-hover)] disabled:opacity-40 transition-colors"
        >
          Send
        </button>
      </form>
    </div>
  );
}
