'use client';
/* The Fiber / Gin choice at the top of the sidebar: a pill with a coloured knob that slides to the
   active framework. The knob takes --theme (the open collection, or the framework's default): Fiber's
   colours are pastels, so the active label is dark; Gin's are dark shades, so it is white. */
import type { Fw } from '@/lib/docs';
import { cx } from './cx';

const NAME: Record<Fw, string> = { fiber: 'Fiber', gin: 'Gin' };
const FWS: Fw[] = ['fiber', 'gin'];

export function FwSwitch({ fw, label, onPick }: { fw: Fw; label: string; onPick: (f: Fw) => void }) {
  return (
    <div className="relative mx-1 grid h-11 grid-cols-2 rounded-full border border-line bg-hover p-1" role="radiogroup" aria-label={label}>
      <span
        aria-hidden
        className={cx(
          'absolute top-1 bottom-1 left-1 w-[calc(50%-4px)] rounded-full bg-[linear-gradient(135deg,var(--theme),color-mix(in_srgb,var(--theme)_65%,#000))] shadow-[0_4px_12px_-4px_var(--theme)] transition-[translate] duration-200 motion-reduce:transition-none',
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
            'relative cursor-pointer rounded-full border-0 bg-transparent font-sans text-[14px] font-bold transition-colors duration-200 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand motion-reduce:transition-none',
            fw !== f ? 'text-mute hover:text-ink' : f === 'gin' ? 'text-white' : 'text-tile-ink',
          )}
        >
          {NAME[f]}
        </button>
      ))}
    </div>
  );
}
