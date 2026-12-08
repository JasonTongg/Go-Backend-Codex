import type { NextConfig } from 'next';

/* A static export: `npm run build` writes plain files to out/ that any static host can serve.
   Asset paths are relative (./_next/...) so the same files also work from a sub-folder. */
const nextConfig: NextConfig = {
  output: 'export',
  assetPrefix: process.env.NODE_ENV === 'production' ? './' : undefined,
  images: { unoptimized: true },
  /* keep Turbopack in this folder (a stray lockfile in a parent folder confuses it) */
  turbopack: { root: import.meta.dirname },
};

export default nextConfig;
