/* Footer on every page: who made the site, with LinkedIn and GitHub links.
   It is fixed to the bottom of the window, so it is always visible without scrolling.
   It is 44px tall (plus the phone's bottom safe area); Codex.tsx leaves that much room
   under the page and the sidebar, so nothing hides behind it.
   lucide-react has no brand logos, so the two marks are drawn here. */
import { Heart } from 'lucide-react';
import { T, type Lang } from '@/lib/i18n';

export const AUTHOR = {
  name: 'Jason',
  linkedin: 'https://www.linkedin.com/in/jason-tong-42600319a/',
  github: 'https://github.com/JasonTongg',
};

const GithubMark = () => (
  <svg viewBox="0 0 16 16" className="h-4 w-4 flex-none fill-current" aria-hidden="true">
    <path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8z" />
  </svg>
);

/* a rounded square with "in" cut out of it */
const LinkedinMark = () => (
  <svg viewBox="0 0 24 24" className="h-4 w-4 flex-none fill-current" aria-hidden="true">
    <path
      fillRule="evenodd"
      d="M6 2h12a4 4 0 0 1 4 4v12a4 4 0 0 1-4 4H6a4 4 0 0 1-4-4V6a4 4 0 0 1 4-4zM6 10h3v8H6zm1.5-5a1.75 1.75 0 1 0 0 3.5 1.75 1.75 0 0 0 0-3.5zM11 10h2.9v1.2c.5-.8 1.5-1.4 2.8-1.4 2.2 0 3.3 1.4 3.3 3.9V18h-3v-3.9c0-1.1-.4-1.8-1.4-1.8-1 0-1.6.7-1.6 1.8V18h-3z"
    />
  </svg>
);

const LINK =
  'inline-flex items-center gap-[6px] rounded-lg border border-line px-[9px] py-[3px] text-[13px] font-semibold text-ink no-underline hover:border-brand hover:text-brand max-phone:px-[7px] max-phone:py-[5px]';

export default function Credit({ lang }: { lang: Lang }) {
  return (
    <footer className="fixed inset-x-0 bottom-0 z-30 flex h-[calc(44px_+_env(safe-area-inset-bottom,0px))] items-center justify-center gap-x-3 border-t border-line/60 bg-bg/45 pr-[max(16px,env(safe-area-inset-right,0px))] pb-[env(safe-area-inset-bottom,0px)] pl-[max(16px,env(safe-area-inset-left,0px))] text-[13px] whitespace-nowrap text-mute backdrop-blur-md max-narrow:gap-x-2">
      <span className="group inline-flex items-center gap-[5px]">
        {T[lang].made}
        <Heart
          className="h-4 w-4 fill-current text-[#f43f5e] transition-[scale] duration-200 group-hover:scale-125 motion-reduce:transition-none"
          aria-label={T[lang].love}
          role="img"
        />
        {T[lang].by} <b className="font-semibold text-ink">{AUTHOR.name}</b>
      </span>
      <a className={LINK} href={AUTHOR.linkedin} target="_blank" rel="noopener noreferrer" aria-label="LinkedIn">
        <LinkedinMark />
        <span className="max-phone:hidden">LinkedIn</span>
      </a>
      <a className={LINK} href={AUTHOR.github} target="_blank" rel="noopener noreferrer" aria-label="GitHub">
        <GithubMark />
        <span className="max-phone:hidden">GitHub</span>
      </a>
    </footer>
  );
}
