import { useState, useEffect, useCallback } from 'react';

const STORAGE_KEY = 'chatArxiv_darkMode';

function loadTheme(): boolean {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw !== null) return raw === 'true';
    return window.matchMedia('(prefers-color-scheme: dark)').matches;
  } catch {
    return false;
  }
}

function applyTheme(dark: boolean) {
  document.documentElement.classList.toggle('dark', dark);
}

export function useTheme() {
  const [dark, setDark] = useState(loadTheme);

  useEffect(() => {
    applyTheme(dark);
    try {
      localStorage.setItem(STORAGE_KEY, String(dark));
    } catch { /* ignore */ }
  }, [dark]);

  const toggle = useCallback(() => setDark((d) => !d), []);

  return { dark, toggle };
}
