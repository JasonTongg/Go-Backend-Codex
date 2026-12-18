/* TEMPORARY: candidate looks for Gin mode, so the reader can compare them on the real site and pick one.
   Once one is chosen, its colours move into the manifest (colorGin) and this file, the picker in
   Codex.tsx and the other styles' CSS (app/globals.css, [data-gs]) are removed.
   Each palette maps a collection id to [fill, text on a light background, text on a dark background]. */
export type Tone = [string, string, string?];

export const GIN_STYLES = ['deep', 'solid', 'earthy', 'mono', 'bold'] as const;
export type GinStyle = (typeof GIN_STYLES)[number];
export const GS_KEY = 'ginStyle';
export const GS_LABEL: Record<GinStyle, string> = {
  deep: 'Elegan gelap',
  solid: 'Solid modern',
  earthy: 'Earthy hangat',
  mono: 'Monokrom',
  bold: 'Bold',
};

const MONO: Tone = ['#18a957', '#0a7a3c', '#3ddc84'];

/* bold uses the manifest's colorGin, so it has no entry here */
export const GIN_PALETTES: Record<Exclude<GinStyle, 'bold'>, Record<string, Tone>> = {
  deep: {
    gin: ['#0f7a4f', '#0f7a4f', '#5fd9a0'],
    'gin-validation': ['#a8500a', '#a8500a', '#f8b866'],
    redis: ['#5b3cc4', '#5b3cc4', '#b4a2ff'],
    gorm: ['#b4441c', '#b4441c', '#ff9f7a'],
    viper: ['#0e7468', '#0e7468', '#5fd6c6'],
    wire: ['#b0234f', '#b0234f', '#ff8fb0'],
    pointer: ['#4f6b12', '#4f6b12', '#b8de6a'],
    caching: ['#2346b8', '#2346b8', '#8fb0ff'],
    'rate-limit': ['#0b6690', '#0b6690', '#6cc8f2'],
    jwt: ['#7d5a00', '#7d5a00', '#f2cd55'],
    mysql: ['#9b1f7d', '#9b1f7d', '#f08ad8'],
    postgresql: ['#3f4f68', '#3f4f68', '#a9b8d0'],
    'tips-sql': ['#7428b0', '#7428b0', '#cf9cff'],
  },
  solid: {
    gin: ['#15803d', '#15803d', '#4ade80'],
    'gin-validation': ['#c2410c', '#c2410c', '#fb923c'],
    redis: ['#6d28d9', '#6d28d9', '#a78bfa'],
    gorm: ['#b91c1c', '#b91c1c', '#f87171'],
    viper: ['#0f766e', '#0f766e', '#2dd4bf'],
    wire: ['#be185d', '#be185d', '#f472b6'],
    pointer: ['#4d7c0f', '#4d7c0f', '#a3e635'],
    caching: ['#1d4ed8', '#1d4ed8', '#60a5fa'],
    'rate-limit': ['#0369a1', '#0369a1', '#38bdf8'],
    jwt: ['#a16207', '#a16207', '#facc15'],
    mysql: ['#a21caf', '#a21caf', '#e879f9'],
    postgresql: ['#334155', '#334155', '#94a3b8'],
    'tips-sql': ['#7e22ce', '#7e22ce', '#c084fc'],
  },
  earthy: {
    gin: ['#4f6b2c', '#4f6b2c', '#b5cc8a'],
    'gin-validation': ['#86600c', '#86600c', '#e6c06a'],
    redis: ['#a8492b', '#a8492b', '#e59a7e'],
    gorm: ['#7a4a5c', '#7a4a5c', '#d4a3b5'],
    viper: ['#3f6f63', '#3f6f63', '#9cc9bc'],
    wire: ['#9a3434', '#9a3434', '#e39090'],
    pointer: ['#5c6b1f', '#5c6b1f', '#c3cf7c'],
    caching: ['#3e5a7a', '#3e5a7a', '#a3bad4'],
    'rate-limit': ['#a35a14', '#a35a14', '#e8b07a'],
    jwt: ['#6b4a2b', '#6b4a2b', '#cfae8e'],
    mysql: ['#5e3a6e', '#5e3a6e', '#c3a3d1'],
    postgresql: ['#5d5a52', '#5d5a52', '#bdb8ac'],
    'tips-sql': ['#2f6070', '#2f6070', '#8fc3d1'],
  },
  mono: new Proxy({} as Record<string, Tone>, { get: () => MONO }),
};
