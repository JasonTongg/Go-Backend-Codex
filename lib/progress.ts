/* Reading progress, kept in this browser (localStorage): how much of each chapter the reader has done
   (1 = read to the end; a slide chapter counts the share of slides reached) and the chapter they had open
   last, for "continue learning". Pages are keyed `collection--page`. Other tabs see changes through the
   storage event. */
import { useSyncExternalStore } from 'react';

export type Progress = { read: Record<string, number>; last: { key: string; t: number } | null };

const KEY = 'progress:v1';
const EMPTY: Progress = { read: {}, last: null };
let cache: Progress | null = null;
const subs = new Set<() => void>();

function load(): Progress {
  if (cache) return cache;
  try {
    const v = JSON.parse(localStorage.getItem(KEY) || 'null');
    cache = v && typeof v.read === 'object' && v.read ? { read: v.read, last: v.last ?? null } : EMPTY;
  } catch {
    cache = EMPTY;
  }
  return cache;
}

function save(next: Progress) {
  cache = next;
  try {
    localStorage.setItem(KEY, JSON.stringify(next));
  } catch {
    /* storage blocked: progress lives only until the page closes */
  }
  subs.forEach((f) => f());
}

/* the share of a chapter done (0..1). It only grows, so going back a few slides doesn't undo progress. */
export function markRead(key: string, share = 1) {
  const p = load();
  const v = Math.max(0, Math.min(1, share));
  if ((p.read[key] ?? 0) >= v) return;
  save({ ...p, read: { ...p.read, [key]: v } });
}

/* the chapter open right now: where "continue learning" goes */
export function setLast(key: string) {
  const p = load();
  if (p.last?.key === key) return;
  save({ ...p, last: { key, t: Date.now() } });
}

export function resetProgress() {
  save(EMPTY);
}

function subscribe(f: () => void) {
  subs.add(f);
  const onStorage = (e: StorageEvent) => {
    if (e.key !== KEY) return;
    cache = null;
    f();
  };
  addEventListener('storage', onStorage);
  return () => {
    subs.delete(f);
    removeEventListener('storage', onStorage);
  };
}

export function useProgress(): Progress {
  return useSyncExternalStore(subscribe, load, () => EMPTY);
}

/* A collection's progress: each chapter counts as 1 (its share done); each collection shown inside it
   (manifest `parent`, e.g. a finished project) counts as one more unit, by its own share. */
export function share(p: Progress, colId: string, pageIds: string[]): { done: number; total: number } {
  const done = pageIds.reduce((s, id) => s + (p.read[colId + '--' + id] ?? 0), 0);
  return { done, total: pageIds.length };
}
export function colShare(p: Progress, col: { id: string; pages: { id: string }[] }, sub: { id: string; pages: { id: string }[] }[] = []) {
  const own = share(p, col.id, col.pages.map((x) => x.id));
  const kidsDone = sub.reduce((s, k) => {
    const r = share(p, k.id, k.pages.map((x) => x.id));
    return s + (r.total ? r.done / r.total : 0);
  }, 0);
  const done = own.done + kidsDone,
    total = own.total + sub.length;
  return { done, total, pct: total ? Math.round((100 * done) / total) : 0 };
}

export const pageKey = (pg: { col: { id: string }; id: string }) => pg.col.id + '--' + pg.id;
