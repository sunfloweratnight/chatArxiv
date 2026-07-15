type DateStyle = 'short' | 'long';

export function formatDate(iso: string, style: DateStyle = 'short'): string {
  if (!iso) return style === 'long' ? 'Unknown' : '?';
  try {
    const d = new Date(iso);
    if (style === 'long') {
      return d.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
      });
    }
    return d.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    });
  } catch {
    return iso.slice(0, 10);
  }
}
