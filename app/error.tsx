'use client';
/* Next.js error boundary for the page: if anything throws while rendering, show a short message and
   a button that re-renders the page in place (no reload, the loaded docs stay in memory).
   A script file that is gone because a new version was published (ChunkLoadError) cannot be fixed in
   place, so the page reloads itself once to pick up the new version. */
import { useEffect } from 'react';
import { RotateCw } from 'lucide-react';

const TEXT = {
  id: { msg: 'Ada yang tidak beres saat menampilkan halaman ini.', retry: 'Coba lagi' },
  en: { msg: 'Something went wrong while showing this page.', retry: 'Try again' },
};

const isChunkError = (e: Error) => e.name === 'ChunkLoadError' || /Loading (CSS )?chunk|Failed to fetch dynamically imported module/i.test(e.message);

export default function PageError({ error, reset }: { error: Error; reset: () => void }) {
  useEffect(() => {
    if (!isChunkError(error)) return;
    try {
      if (sessionStorage.getItem('chunk-reload')) return;
      sessionStorage.setItem('chunk-reload', '1');
    } catch {
      return;
    }
    location.reload();
  }, [error]);

  let lang: 'id' | 'en' = 'id';
  try {
    if (localStorage.getItem('lang') === 'en') lang = 'en';
  } catch {
    /* ignore */
  }
  const t = TEXT[lang];

  return (
    <div className="mx-auto my-[60px] max-w-[760px] px-4 text-mute">
      <p className="m-0 mb-3">{t.msg}</p>
      <button
        type="button"
        className="inline-flex h-10 cursor-pointer items-center gap-[6px] rounded-[9px] border border-line bg-bg px-4 font-sans text-[14px] leading-[normal] font-semibold text-ink hover:border-brand hover:text-brand"
        onClick={reset}
      >
        <RotateCw className="h-4 w-4" aria-hidden />
        {t.retry}
      </button>
    </div>
  );
}
