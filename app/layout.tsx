import type { Metadata, Viewport } from 'next';
import { Inter, Inter_Tight, JetBrains_Mono } from 'next/font/google';
import './globals.css';

/* Fonts are downloaded at build time and served with the site (no request to Google, no render-blocking
   stylesheet). Each sets a CSS variable that the Tailwind font tokens in globals.css read. */
const inter = Inter({ subsets: ['latin'], weight: ['400', '500', '600'], variable: '--font-inter', display: 'swap' });
const interTight = Inter_Tight({ subsets: ['latin'], weight: ['600', '700'], variable: '--font-inter-tight', display: 'swap' });
const mono = JetBrains_Mono({ subsets: ['latin'], weight: ['400', '500', '600'], variable: '--font-jetbrains', display: 'swap' });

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

/* Apply the saved theme and framework (Fiber/Gin palette, key FW_KEY in Codex.tsx) before first paint,
   so dark mode and the Fiber colours do not flash */
const themeScript = `try{var d=document.documentElement,t=localStorage.getItem('theme');if(t==='light'||t==='dark')d.dataset.theme=t;if(localStorage.getItem('framework')==='fiber')d.dataset.fw='fiber'}catch(e){}`;

/* Vercel Web Analytics without the npm package: Vercel serves the script at /_vercel/insights/script.js
   once Analytics is enabled for the project. Vercel sets VERCEL=1 during its builds, so the tag is left out
   of local and claude.ai artifact builds, where that path does not exist. */
const onVercel = process.env.VERCEL === '1';
const vaQueue = `window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)}`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="id" suppressHydrationWarning className={`${inter.variable} ${interTight.variable} ${mono.variable}`}>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
        {onVercel && (
          <>
            <script dangerouslySetInnerHTML={{ __html: vaQueue }} />
            <script defer src="/_vercel/insights/script.js" />
          </>
        )}
      </head>
      <body>{children}</body>
    </html>
  );
}
