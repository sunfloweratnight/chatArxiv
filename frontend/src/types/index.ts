export interface Paper {
  title: string;
  authors: string[];
  summary: string;
  published: string;
  categories: string[];
  pdf_url: string;
  arxiv_id: string;
  short_id: string;
}

export interface Category {
  code: string;
  label: string;
  group: string;
  /** Paper count in backend cache (0 if cache not ready) */
  count?: number;
}

export interface PapersResponse {
  papers: Paper[];
  total: number;
  page: number;
  page_size: number;
  has_more: boolean;
  /** Total papers across all categories in the cache (before filtering) */
  cache_total: number;
  /** ISO timestamp of when the cache was last refreshed from arXiv */
  last_updated: string | null;
  query?: string;
}

export interface ChatResponse {
  answer: string;
  source: 'demo' | 'openai';
}

/** Maps arXiv category code prefixes to their group color accent */
export const CATEGORY_GROUP_COLORS: Record<string, string> = {
  cs: '#3B82F6',
  'astro-ph': '#8B5CF6',
  'cond-mat': '#7C3AED',
  'gr-qc': '#6366F1',
  'hep-th': '#A855F7',
  'hep-ph': '#C084FC',
  'hep-ex': '#A78BFA',
  'hep-lat': '#818CF8',
  'math-ph': '#8B5CF6',
  quant: '#06B6D4',
  physics: '#EC4899',
  nucl: '#F43F5E',
  math: '#10B981',
  stat: '#F59E0B',
  'q-bio': '#059669',
  'q-fin': '#D97706',
  econ: '#E11D48',
  eess: '#14B8A6',
  nlin: '#EC4899',
};

export function getGroupColor(catCode: string): string {
  if (CATEGORY_GROUP_COLORS[catCode]) return CATEGORY_GROUP_COLORS[catCode];
  const prefix = catCode.split('.')[0];
  if (CATEGORY_GROUP_COLORS[prefix]) return CATEGORY_GROUP_COLORS[prefix];
  return '#6B7280';
}
