# 検索向けの設定

対象: https://tomotravel-pm.com/ （Netlify / GitHub: tom1147/Tomotravel）

## 仕組み

`scripts/build_seo.py` が全ページのHTMLを読み、次をまとめて作る。

- canonical、OGP、構造化データ（JSON-LD）、パンくず。JSON-LDは画面に見える内容と一致させる。
- `sitemap.xml`、`sitemap.html`、`_redirects`、`llms.txt`

`scripts/verify_seo.py` は、リンク切れ、孤立したページ、日付や説明の不一致を調べる。本番ビルドの前にも必ず実行され、エラーがあると公開が止まる。

## ページの種類

各ページの `<meta name="site-page-type">` で決まる。`guide` は `Article`、街や一覧は `CollectionPage`、`about` は `ProfilePage`、旅行記は `BlogPosting` になる。

## 日付

- 旅行記の更新日は、`modifiedOn` か公開日。作り直しただけでは変わらない。
- サイト全体のタイトルやリンクを変えたときだけ、`scripts/site_shell.py` の `UPDATED` を実際の日付にする。サイトマップの更新日に使う。毎日機械的に変えない。
- CSSやJSを変えたときは、同じファイルの `VERSION` と `I18N_VERSION` も変える。

## 住所を変えるとき

- 旧URLは `build_seo.py` の `ALIASES` に加える。`_redirects` に301で出力される。
- `/page/ /page 301!` のような末尾の斜線だけの転送は、無限転送になるので書かない。

## 検索に出さないページ

`build_seo.py` の `NOINDEX` と `_headers` に加え、HTMLにも `noindex` を入れる。

## 英語のページ

`/en/` 以下は、検索から直接来る人のための英語ページ。日本語ページと `hreflang` で結ばれている。追加するときは、`scripts/guide_content.py` の対象ガイドに `'english': True` を付ける。`/en/ktv/` は、日本語のKTVのページと辞書から自動で作られる。訳のない文があると、生成が止まって知らせる。

## 店の休業や料金の変更

1. `scripts/ktv_content.py` の `SHOPS` を直す。KTVマップの料金表、旅先ガイド、英語のページに反映される。休業中は `closed` を付ける。
   店のページの本文（`ktv/charm.html` など）と英語（`i18n/en/pages/ktv/`）は、別に手で直す。
2. 店のJSON-LDは `docs/ktv-business-data.json`。休業中の店に、現在の営業時間や料金を残さない。
3. New Kai Moanaは2026年9月19日の時点で改装休業中と案内している。再開を確認したら、`closed` と `status` を直し、`ktv/newkaimoana.html` と `ktv/indexktv.html` の案内を外し、JSON-LDに営業時間を戻す。

## 動画

- 動画を追加したら `python scripts/collect_video_metadata.py` を実行する（公開ページを読むので通信が必要）。
- `/videos/` は旅行記の動画から自動で作られる。視聴ページは `build_site_pages.py` の `WATCH` で決める。
- 動画リンクのクリックは、GA4の `video_link_click` で計測する。再生回数ではない。

## 公開したあと

- `python scripts/verify_live_archive.py` で、公開された記事と写真を確認する。
- Search Consoleでサイトマップ（`https://tomotravel-pm.com/sitemap-index.xml`）を送る。

参考: [構造化データのガイドライン](https://developers.google.com/search/docs/appearance/structured-data/sd-policies)、[動画SEO](https://developers.google.com/search/docs/appearance/video)、[Netlifyの転送](https://docs.netlify.com/manage/routing/redirects/redirect-options/)
