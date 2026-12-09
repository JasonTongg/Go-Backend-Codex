/* The Go Backend Codex mark: a reference book in the brand colour with coloured index tabs
   sticking out of its edge (one per collection colour) and a terminal prompt on the cover.
   It reads var(--brand) and var(--bg), so it follows light and dark mode.
   app/icon.svg is the same drawing with fixed colours, used as the favicon. */
import { cx } from './cx';

export function LogoMark({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 32 32" aria-hidden="true" className={cx('flex-none', className)}>
      <rect x="18" y="5" width="12" height="6" rx="2.5" fill="#ff9b8f" />
      <rect x="18" y="13" width="12" height="6" rx="2.5" fill="#93b0ff" />
      <rect x="18" y="21" width="12" height="6" rx="2.5" fill="#7fe0b5" />
      <rect x="2" y="2" width="22" height="28" rx="5" fill="var(--brand)" />
      <path d="M7 2.5v27" stroke="var(--bg)" strokeOpacity=".3" strokeWidth="1.5" />
      <path
        d="M10 11.5l4.5 4.5-4.5 4.5M16.5 21h4.5"
        fill="none"
        stroke="var(--bg)"
        strokeWidth="2.6"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

/* mark + wordmark, as used in the top bar. It never shrinks; the wordmark only shows when the bar is
   wide enough (> 900px, where there is no menu button), below that the mark alone. */
export function Logo() {
  return (
    <a
      className="flex flex-none items-center gap-[10px] font-display text-[18px] leading-none font-bold tracking-[-0.01em] whitespace-nowrap text-ink no-underline"
      href="#"
      aria-label="Go Backend Codex"
    >
      <LogoMark className="h-8 w-8 max-narrow:h-7 max-narrow:w-7" />
      <span className="max-tablet:hidden">
        Go Backend <span className="text-brand">Codex</span>
      </span>
    </a>
  );
}
