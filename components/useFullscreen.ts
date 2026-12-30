'use client';
/* Full screen for one box (the slide deck, the example project viewer). Uses the browser's Fullscreen API
   on that element; where an element can't go full screen (iPhone Safari), the box covers the window
   instead (`fixed inset-0`), and Esc leaves it. Either way `on` tells the box to drop its page-sized
   height and fill the screen. F toggles it when `keys` is true (the active panel in split view). */
import { useCallback, useEffect, useState, type RefObject } from 'react';

/* classes for the box while it is full screen: cover the window above the site's bars (z-30…40) */
export const FULL = 'fixed inset-0 z-[60] m-0 h-auto max-w-none bg-bg p-2 min-[641px]:p-3';

const typing = (e: KeyboardEvent) => {
  const el = e.target as HTMLElement | null;
  return !!el && (el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName));
};

export function useFullscreen(box: RefObject<HTMLElement | null>, keys: boolean) {
  const [native, setNative] = useState(false);
  const [fake, setFake] = useState(false);

  useEffect(() => {
    const onChange = () => {
      setNative(!!box.current && document.fullscreenElement === box.current);
    };
    document.addEventListener('fullscreenchange', onChange);
    return () => {
      document.removeEventListener('fullscreenchange', onChange);
    };
  }, [box]);

  /* leave full screen when the box goes away (another chapter opens) */
  useEffect(() => {
    const el = box.current;
    return () => {
      if (el && document.fullscreenElement === el) document.exitFullscreen().catch(() => {});
    };
  }, [box]);

  const toggle = useCallback(() => {
    const el = box.current;
    if (!el) return;
    if (document.fullscreenElement === el) {
      document.exitFullscreen().catch(() => {});
      return;
    }
    if (fake) {
      setFake(false);
      return;
    }
    if (document.fullscreenEnabled && el.requestFullscreen) {
      el.requestFullscreen().catch(() => {
        setFake(true);
      });
    } else setFake(true);
  }, [box, fake]);

  /* the window-covering fallback: no page scroll behind it, Esc closes it (unless something inside,
     such as the slide list, used that Esc already) */
  useEffect(() => {
    if (!fake) return;
    const html = document.documentElement;
    const was = html.style.overflow;
    html.style.overflow = 'hidden';
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && !e.defaultPrevented) setFake(false);
    };
    addEventListener('keydown', onKey);
    return () => {
      html.style.overflow = was;
      removeEventListener('keydown', onKey);
    };
  }, [fake]);

  useEffect(() => {
    if (!keys) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || e.repeat || typing(e)) return;
      if (e.key !== 'f' && e.key !== 'F') return;
      e.preventDefault();
      toggle();
    };
    addEventListener('keydown', onKey);
    return () => {
      removeEventListener('keydown', onKey);
    };
  }, [keys, toggle]);

  return { on: native || fake, toggle };
}
