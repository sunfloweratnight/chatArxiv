import type { Category, PapersResponse } from '../types';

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
): Promise<PapersResponse> {
  const params = new URLSearchParams({
    cats: categories.join(','),
    page: String(page),
    page_size: String(pageSize),
  });
  const res = await fetch(`${API_BASE}/papers?${params}`);
  if (!res.ok) throw new Error(`Failed to load papers: ${res.status}`);
  return res.json();
}

export async function refreshCache(): Promise<{ status: string; total?: number; last_updated?: string }> {
  const res = await fetch(`${API_BASE}/refresh`, { method: 'POST' });
  if (!res.ok) throw new Error(`Failed to refresh cache: ${res.status}`);
  return res.json();
}
