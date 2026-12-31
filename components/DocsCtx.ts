'use client';
/* What the ask engine needs, for views deep inside the page (a slide's "Tanya" panel): the pages and
   collections Tanya searches (the same arrays, so its index is built once), whether their text has
   loaded, and how to open a chapter at a heading. Provided by Codex.tsx. */
import { createContext } from 'react';
import type { Col, Page } from '@/lib/docs';

export type DocsInfo = { pages: Page[]; cols: Col[]; ready: boolean; go: (target: string, heading: string | null) => void };
export const DocsCtx = createContext<DocsInfo | null>(null);
