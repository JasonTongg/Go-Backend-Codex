'use client';
/* The Fiber / Gin choice at the top of the sidebar.
   TEMPORARY: four looks (cards, pill, tabs, card) are shown together so the reader can pick one; the
   others are removed afterwards. Colours come from --theme (the open collection, or the framework's
   default): Fiber's are pastels, so text on them is dark; Gin's are dark shades, so text is white. */
import { ArrowLeftRight, Check } from 'lucide-react';
import type { Fw } from '@/lib/docs';
import type { Lang } from '@/lib/i18n';
import { cx } from './cx';

export type FwLook = 'cards' | 'pill' | 'tabs' | 'card';

const NAME: Record<Fw, string> = { fiber: 'Fiber', gin: 'Gin' };
const SUB: Record<Lang, Record<Fw, string>> = {
  id: { fiber: 'gaya Express', gin: 'berbasis httprouter' },
  en: { fiber: 'Express-style', gin: 'httprouter-based' },
};
const USES: Record<Lang, (f: string) => string> = {
  id: (f) => 'Contoh kode memakai ' + f,
  en: (f) => 'Code examples use ' + f,
};
const SWITCH_TO: Record<Lang, (f: string) => string> = {
  id: (f) => 'Ganti ke ' + f,
  en: (f) => 'Switch to ' + f,
};
const FWS: Fw[] = ['fiber', 'gin'];
const FILL = 'bg-[linear-gradient(135deg,var(--theme),color-mix(in_srgb,var(--theme)_65%,#000))]';
const RING = 'focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand';

export function FwSwitch({ look, fw, lang, label, onPick }: { look: FwLook; fw: Fw; lang: Lang; label: string; onPick: (f: Fw) => void }) {
  /* text on the --theme fill: dark on Fiber's pastels, white on Gin's dark shades */
  const onFill = fw === 'gin' ? 'text-white' : 'text-tile-ink';
  const other: Fw = fw === 'gin' ? 'fiber' : 'gin';

  if (look === 'card')
    return (
      <div className={cx('mx-1 rounded-2xl p-[14px] shadow-[0_10px_24px_-14px_var(--theme)]', FILL, onFill)}>
        <p className="m-0 text-[11px] leading-none font-semibold tracking-[.08em] uppercase opacity-80">{label}</p>
        <p className="mt-[6px] mb-0 font-display text-[22px] leading-none font-extrabold">{NAME[fw]}</p>
        <p className="mt-[6px] mb-3 text-[12.5px] leading-[1.35] opacity-85">{USES[lang](NAME[fw])}</p>
        <button
          type="button"
          onClick={() => onPick(other)}
          className={cx('inline-flex h-8 cursor-pointer items-center gap-[6px] rounded-lg border-0 bg-white/20 px-3 text-[13px] font-semibold text-inherit hover:bg-white/30', RING)}
        >
          <ArrowLeftRight className="h-[14px] w-[14px]" aria-hidden />
          {SWITCH_TO[lang](NAME[other])}
        </button>
      </div>
    );

  if (look === 'tabs')
    return (
      <div className="mx-1 flex gap-6 border-b border-line px-2" role="radiogroup" aria-label={label}>
        {FWS.map((f) => (
          <button
            key={f}
            type="button"
            role="radio"
            aria-checked={fw === f}
            onClick={() => onPick(f)}
            className={cx(
              '-mb-px cursor-pointer border-0 border-b-[3px] bg-transparent px-0 pt-1 pb-2 font-display text-[17px] font-bold transition-colors duration-150 motion-reduce:transition-none',
              RING,
              fw === f ? 'border-[var(--theme)] text-ink' : 'border-transparent text-mute hover:text-ink',
            )}
          >
            {NAME[f]}
          </button>
        ))}
      </div>
    );

  if (look === 'pill')
    return (
      <div className="relative mx-1 grid h-11 grid-cols-2 rounded-full border border-line bg-hover p-1" role="radiogroup" aria-label={label}>
        <span
          aria-hidden
          className={cx(
            'absolute top-1 bottom-1 left-1 w-[calc(50%-4px)] rounded-full shadow-[0_4px_12px_-4px_var(--theme)] transition-[translate] duration-200 motion-reduce:transition-none',
            FILL,
            fw === 'gin' && 'translate-x-full',
          )}
        />
        {FWS.map((f) => (
          <button
            key={f}
            type="button"
            role="radio"
            aria-checked={fw === f}
            onClick={() => onPick(f)}
            className={cx(
              'relative cursor-pointer rounded-full border-0 bg-transparent font-sans text-[14px] font-bold transition-colors duration-200 motion-reduce:transition-none',
              RING,
              fw === f ? onFill : 'text-mute hover:text-ink',
            )}
          >
            {NAME[f]}
          </button>
        ))}
      </div>
    );

  /* cards */
  return (
    <div className="mx-1 grid grid-cols-2 gap-2" role="radiogroup" aria-label={label}>
      {FWS.map((f) => {
        const on = fw === f;
        return (
          <button
            key={f}
            type="button"
            role="radio"
            aria-checked={on}
            onClick={() => onPick(f)}
            className={cx(
              'relative flex cursor-pointer items-center gap-2 rounded-xl border p-[10px] text-left transition-[background,border-color] duration-150 motion-reduce:transition-none',
              RING,
              on ? cx('border-transparent shadow-[0_8px_18px_-10px_var(--theme)]', FILL, onFill) : 'border-line bg-bg text-ink hover:border-[var(--theme)]',
            )}
          >
            <span
              className={cx(
                'grid h-8 w-8 flex-none place-items-center rounded-full font-display text-[15px] font-extrabold',
                on ? 'bg-white/25' : 'bg-hover text-mute',
              )}
            >
              {NAME[f][0]}
            </span>
            <span className="flex min-w-0 flex-col">
              <b className="text-[14px] leading-[1.2]">{NAME[f]}</b>
              <span className={cx('truncate text-[11px] leading-[1.3]', on ? 'opacity-85' : 'text-mute')}>{SUB[lang][f]}</span>
            </span>
            {on && <Check className="absolute top-[6px] right-[6px] h-[14px] w-[14px]" aria-hidden />}
          </button>
        );
      })}
    </div>
  );
}
