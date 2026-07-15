import { useState, useEffect, useRef } from 'react';
import { fetchEli5 } from '../api/arxiv';

/** Fetch ELI5 summary when the card enters the viewport. */
export function useEli5(shortId: string, enabled: boolean = true) {
  const [eli5, setEli5] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [source, setSource] = useState<string | null>(null);
  const ref = useRef<HTMLDivElement>(null);
  const fetchedRef = useRef(false);

  useEffect(() => {
    setEli5(null);
    setSource(null);
    fetchedRef.current = false;
  }, [shortId]);

  useEffect(() => {
    if (!enabled) return;
    const el = ref.current;
    if (!el) return;

    const observer = new IntersectionObserver(
      (entries) => {
        if (!entries[0]?.isIntersecting || fetchedRef.current) return;
        fetchedRef.current = true;
        setLoading(true);
        fetchEli5(shortId)
          .then((res) => {
            setEli5(res.eli5);
            setSource(res.source);
          })
          .catch(() => {
            fetchedRef.current = false;
          })
          .finally(() => setLoading(false));
      },
      { rootMargin: '100px' },
    );

    observer.observe(el);
    return () => observer.disconnect();
  }, [shortId, enabled]);

  return { eli5, loading, source, ref };
}
