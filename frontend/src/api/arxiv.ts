import type { Category, PapersResponse, ChatResponse, Eli5Response } from '../types';

const API_BASE = '/api';

export async function fetchCategories(): Promise<Category[]> {
  const res = await fetch(`${API_BASE}/categories`);
  if (!res.ok) throw new Error(`Failed to load categories: ${res.status}`);
  const data = await res.json();
  return data.categories;
}

export async function fetchPapers(
  categories: string[],
  page: number = 1,
  pageSize: number = 20,
  query: string = '',
): Promise<PapersResponse> {
  const params = new URLSearchParams({
    cats: categories.join(','),
    page: String(page),
    page_size: String(pageSize),
  });
  if (query.trim()) {
    params.set('q', query.trim());
  }
  const res = await fetch(`${API_BASE}/papers?${params}`);
  if (!res.ok) throw new Error(`Failed to load papers: ${res.status}`);
  return res.json();
}

export async function refreshCache(): Promise<{ status: string; total?: number; last_updated?: string }> {
  const res = await fetch(`${API_BASE}/refresh`, { method: 'POST' });
  if (!res.ok) throw new Error(`Failed to refresh cache: ${res.status}`);
  return res.json();
}

export async function askAboutPaper(shortId: string, question: string): Promise<ChatResponse> {
  const res = await fetch(`${API_BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ short_id: shortId, question }),
  });
  if (!res.ok) throw new Error(`Chat request failed: ${res.status}`);
  return res.json();
}

export async function fetchEli5(shortId: string): Promise<Eli5Response> {
  const res = await fetch(`${API_BASE}/eli5/${shortId}`);
  if (!res.ok) throw new Error(`ELI5 request failed: ${res.status}`);
  return res.json();
}
