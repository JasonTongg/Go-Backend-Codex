'use client';
/* Next.js error boundary for the page: if anything throws while rendering, show a short message and
   a button that re-renders the page in place (no reload, the loaded docs stay in memory).
   A script file that is gone because a new version was published (ChunkLoadError) cannot be fixed in
   place, so the page reloads itself to pick up the new version. The guard is a timestamp, not a
   once-per-tab flag: a tab that stays open across several publishes can recover each time, and a
   reload that fails again within 30 seconds stops instead of looping. */
import { useEffect } from 'react';
import { RotateCw } from 'lucide-react';

const TEXT = {
  id: { msg: 'Ada yang tidak beres saat menampilkan halaman ini.', retry: 'Coba lagi' },
  en: { msg: 'Something went wrong while showing this page.', retry: 'Try again' },
};

const isChunkError = (e: Error) => e.name === 'ChunkLoadError' || /Loading (CSS )?chunk|Failed to fetch dynamically imported module/i.test(e.message);

const RELOAD_KEY = 'chunk-reload-at';
const RELOAD_GAP = 30_000;

export default function PageError({ error, reset }: { error: Error; reset: () => void }) {
  const chunk = isChunkError(error);

  useEffect(() => {
    if (!chunk) return;
    try {
      const last = Number(sessionStorage.getItem(RELOAD_KEY)) || 0;
      if (Date.now() - last < RELOAD_GAP) return;
      sessionStorage.setItem(RELOAD_KEY, String(Date.now()));
    } catch {
      return;
    }
    location.reload();
  }, [chunk]);

  let lang: 'id' | 'en' = 'id';
  try {
    if (localStorage.getItem('lang') === 'en') lang = 'en';
  } catch {
    /* ignore */
  }
  const t = TEXT[lang];

  return (
    <div className="mx-auto my-[60px] max-w-[760px] px-4 text-mute">
      <p className="m-0 mb-1">{t.msg}</p>
      {/* the real error, small, so a screenshot is enough to tell what broke */}
      <p className="m-0 mb-3 font-mono text-[12px] break-words opacity-70">{error.message || error.name}</p>
      <button
        type="button"
        className="inline-flex h-10 cursor-pointer items-center gap-[6px] rounded-[9px] border border-line bg-bg px-4 font-sans text-[14px] leading-[normal] font-semibold text-ink hover:border-brand hover:text-brand"
        /* a missing script file needs a fresh page; anything else can re-render in place */
        onClick={() => (chunk ? location.reload() : reset())}
      >
        <RotateCw className="h-4 w-4" aria-hidden />
        {t.retry}
      </button>
    </div>
  );
}
