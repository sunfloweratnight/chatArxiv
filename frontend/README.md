# chatArxiv — Frontend

React + TypeScript + Vite web frontend for browsing arXiv papers. A Twitter-like feed
with category filtering, infinite scroll, and a slide-out detail panel.

## Stack

- **React 19** with TypeScript 6
- **Vite 8** for dev server and builds
- **Tailwind CSS 4** via `@tailwindcss/vite` plugin
- Design tokens from `index.css` (light + dark mode CSS custom properties)

## Quick Start

```bash
cd frontend
npm install
npm run dev
```

The dev server proxies `/api` requests to the FastAPI backend. Make sure the backend
is running on port 8000 — see the [backend README](../backend/README.md) or use the
Vite proxy config in `vite.config.ts`.

## Architecture

```
src/
├── api/          # API client (fetchCategories, fetchPapers, refreshCache)
├── components/   # React components
│   ├── TopBar.tsx       # Sticky header with stats + refresh
│   ├── Sidebar.tsx      # Category filter with checkboxes (grouped)
│   ├── Timeline.tsx     # Infinite-scroll paper feed
│   ├── PaperCard.tsx    # Compact paper card
│   ├── DetailPanel.tsx  # Slide-out detail view with full abstract
│   ├── SkeletonCard.tsx # Loading placeholder
│   └── EmptyState.tsx   # No-results state
├── hooks/
│   └── usePapers.ts     # Central state: categories, pagination, selection
├── types/
│   └── index.ts         # Paper, Category, PapersResponse, helpers
├── App.tsx              # Root layout
├── main.tsx             # React entry point
└── index.css            # Tailwind imports + design tokens + animations
```

## Key Features

- **Category sidebar** — grouped by arXiv discipline (CS, Physics, Math...), with
  per-category paper counts and select-all-by-group
- **Infinite scroll** — IntersectionObserver triggers page loads before the user
  reaches the bottom
- **Detail panel** — animated slide-in from the right with full metadata, abstract,
  and a PDF link; closes on Escape or backdrop click
- **Dark mode** — CSS custom properties handle both themes; add the `dark` class
  to `<html>` to activate
- **State persistence** — selected categories and sidebar state survive page reloads
  via localStorage

## Build

```bash
npm run build     # TypeScript check + Vite production build → dist/
npm run preview   # Preview production build
npm run lint      # ESLint
```
