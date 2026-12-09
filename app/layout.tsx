import type { Metadata, Viewport } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'Go Backend Codex',
  authors: [{ name: 'Jason', url: 'https://github.com/JasonTongg' }],
  other: {
    'claude:viewport-fit-sides': 'cover',
    'claude:search':
      'A bilingual (Indonesian and English) reference for building Go backends: Redis, GORM, validation, Viper, Wire, pointers, caching, rate limiting, JWT, MySQL and PostgreSQL. Readers browse chapters from a sidebar, search them, and ask questions that are answered from the docs without AI. It looks like official language documentation with coloured tabs per topic.',
  },
};

export const viewport: Viewport = { width: 'device-width', initialScale: 1, viewportFit: 'cover' };

/* Apply the saved theme before first paint so dark mode does not flash */
const themeScript = `try{var t=localStorage.getItem('theme');if(t==='light'||t==='dark')document.documentElement.dataset.theme=t}catch(e){}`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="id" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link
          rel="stylesheet"
          href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap"
        />
      </head>
      <body>{children}</body>
    </html>
  );
}
