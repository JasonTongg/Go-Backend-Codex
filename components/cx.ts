/* Join Tailwind class lists, skipping empty and false entries: cx('a', on && 'b') */
export const cx = (...parts: (string | false | null | undefined)[]) => parts.filter(Boolean).join(' ');
