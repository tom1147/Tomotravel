// @ts-check
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

/**
 * 公開先：https://tomotravel-pm.com/portfolio/
 *   英語 /portfolio/ ・ 日本語 /portfolio/ja/ ・ 中国語 /portfolio/zh/
 *
 * SITE_URL       : 公開するドメイン（canonical・OGP・サイトマップのURLに使われます）
 * PORTFOLIO_BASE : 公開するフォルダ（既定は /portfolio/）。独自ドメインの直下で公開するときは / にします。
 */
const site = process.env.SITE_URL || 'https://tomotravel-pm.com';
const base = process.env.PORTFOLIO_BASE || '/portfolio/';

/**
 * 日本語フォント（Zen Kaku Gothic New）は woff2 だけを使う。
 * いまのブラウザはすべて woff2 に対応しているので、古い woff 形式の指定を外して CSS を軽くする（ファイル数も半分になる）。
 */
const woff2Only = {
  name: 'fontsource-woff2-only',
  enforce: 'pre',
  transform(code, id) {
    if (!/@fontsource[\\/].+\.css/.test(id)) return null;
    return { code: code.replace(/,\s*url\([^)]+\.woff\)\s*format\(['"]woff['"]\)/g, ''), map: null };
  },
};

export default defineConfig({
  site,
  base,
  trailingSlash: 'always',
  build: { format: 'directory' },
  integrations: [sitemap({ filter: (page) => !page.includes('/404') })],
  compressHTML: true,
  vite: {
    plugins: [woff2Only],
    // フォントは CSS に埋め込まず、必要な文字のファイルだけを読み込む
    build: { assetsInlineLimit: (file) => (/\.woff2?$/.test(file) ? false : undefined) },
  },
});
