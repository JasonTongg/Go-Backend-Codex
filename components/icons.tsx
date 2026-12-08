export const MenuIcon = () => (
  <svg viewBox="0 0 18 18">
    <path d="M2 4h14M2 9h14M2 14h14" />
  </svg>
);

export const SearchIcon = () => (
  <svg viewBox="0 0 16 16">
    <circle cx="7" cy="7" r="5" />
    <path d="M11 11l4 4" />
  </svg>
);

export const AskIcon = ({ mark = true }: { mark?: boolean }) => (
  <svg viewBox="0 0 24 24">
    <path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z" />
    {mark && <path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6M12 16.5h.01" />}
  </svg>
);

export const MoonIcon = () => (
  <svg viewBox="0 0 24 24">
    <path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z" />
  </svg>
);

export const SunIcon = () => (
  <svg viewBox="0 0 24 24">
    <circle cx="12" cy="12" r="4" />
    <path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" />
  </svg>
);

export const PlusIcon = () => (
  <svg viewBox="0 0 16 16">
    <path d="M8 3v10M3 8h10" />
  </svg>
);

export const CloseIcon = () => (
  <svg viewBox="0 0 16 16">
    <path d="M4 4l8 8M12 4l-8 8" />
  </svg>
);
