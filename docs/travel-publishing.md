# 旅行記の制作・公開手順

既存の旅行記と同じ記事基盤で、マニラサード編の第2回・第3回を公開した。ブログには以前の21記事を含む87記事を掲載する。

| シリーズ | 記事数 |
| --- | ---: |
| タイ編 | 8 |
| マニラ編 | 7 |
| 金沢編 | 1 |
| セブ島フォース編 | 7 |
| ホーチミンセカンド編 | 9 |
| マニラ・セブ最終回編 | 11 |
| 高輪ゲートウェイ編 | 1 |
| マニラセカンド編 | 9 |
| マニラサード編 | 3 |
| ハノイ・ホーチミン編 | 4 |

## 2026-12-12 ブログ全体の再設計

- 初期の21記事（セブ島ファースト・セカンド・サード編の20記事とInsta360 X4の機材記事）も、ほかの記事と同じ記事テンプレートへ移した。URLは変えていない（`/cebu2nd1`・`/cebu2nd2` もそのまま）。
- 本文・見出し・写真の説明・表・PRリンクは公開済みHTMLの文言をそのまま保ち、旧ヘッダー、サイドバー、リンク先のないタグ、旧シェアボタン、重複した前後リンク、本文中のチャンネルボタンだけを除いた。移行結果は `docs/travel-legacy-early.json` に固定し、以後はここを編集する。
- 移行は `scripts/migrate_legacy_articles.py` で一度だけ行った（記録用）。現在のHTMLはすでに新テンプレートなので、再実行するときは移行前のHTMLを `--source-dir` で指定する。
- 写真は元のJPEG/PNG（最大3840px・1枚1MB超）から、1440pxと720pxのWebPを `images/travel/<記事>/photo-NN.webp` に作った。元画像は残している。
- セブ島の3シリーズに一覧ページ `/blog/series-cebu1`・`/blog/series-cebu2`・`/blog/series-cebu3` を追加。機材記事はシリーズ一覧を作らずブログ一覧から案内する（`NO_HUB`）。
- 記事ページ：公開日・旅先・読了目安・動画の長さ、冒頭の「今回の旅のメモ」（要点）、入れ子の目次、PR表記（プロモーションリンクがある記事のみ）、X・LINE・Facebook・リンクコピー、書き手カード、写真付きの前後リンク、ほかのシリーズから選ぶ「あわせて読みたい旅」、読了の進行バー。記事末尾のAdSense（`blog_ads.py`）は従来どおり本番ビルドで1か所に入る。
- シリーズ一覧：旅先・回数・動画の合計時間・動画公開の期間と、ほかのシリーズへの案内。
- ブログトップ：記事数などの数字、新着3本、国別の「旅先とシリーズから選ぶ」、絞り込み（`/search?q=` からの検索語も引き継ぐ）、ブログについてのQ&A（FAQPage）、書き手カード。
- 言語切り替えはヘッダー内に置き、本文に重ならないようにした（`data-lang-switch`）。新しい文言と初期21記事、英語が未作成だったマニラサード編第2・3回の英語を追加済み。
- 共通の書式は `assets/travel-editorial-tokens.css`（書体・シリーズ別の色）と `assets/travel-editorial.css`。読み込みの `?v=` は `build_travel_articles.py` の `ASSET_VERSION` で揃える。

## 編集データ

- `docs/travel-articles.json`：公開本文、公開動画ID、写真、シリーズ、公開日。記事再生成の入力。
- `docs/travel-source-audit.json`：元ファイル名、字幕の種類、動画の尺、原稿の確認事項。公開ビルドからは除外する。
- `docs/travel-design-system.json`：実装前に生成した10系統のページ全体のデザイン案と方針。
- `docs/travel-legacy-articles.json`：先に確認したホーチミン6記事の本文と写真を保存したもの。
- `docs/travel-legacy-early.json`：初期21記事（セブ島1〜3シリーズ・Insta360 X4）の本文、元の公開日、タグ、写真。
- `scripts/video_metadata.json`：公開YouTubeから確認したタイトル・公開日時・動画の長さ。
- `assets/travel-editorial-tokens.css`：シリーズ別の色と書体。
- `assets/travel-editorial.css`：記事、シリーズ一覧、ブログトップのレイアウト。
- `assets/travel-editorial.js`：動画再生、目次、リンクコピー、記事検索の補助。

## 元動画から新しく作るとき

1. 指定フォルダの日本語SRT/TXTと完成動画を確認する。翻訳字幕、前回の回想、タイトルカード、途中に挿入された別動画を区別する。原本は変更しない。
2. 本人のYouTubeの日本語タイトル、内容、長さを照合する。フォルダ名だけで動画を決めない。対応表は `scripts/match_travel_videos.py`、今回の読み取り結果は `artifacts/travel-archive/` にある。
3. 字幕を通読して時系列の原稿を作る。料金は撮影当時の値として扱い、見積額・単価・会計を混同しない。不明な年、店名、費用を推測で補わない。
4. ページ全体のデザイン案を画像生成してから実装する。案に描かれた架空の風景や価格を、実際の旅行記には使わない。
5. `scripts/prepare_article_frames.py` で候補を切り出し、コンタクトシートと原寸画像を確認する。写真は各記事2〜3枚を目安にし、冒頭の動画ポスターにも使用する。
6. 組み込み画像生成でデジタル国旗・字幕・テロップを補修する。実看板、人物の容貌、設備、元のプライバシーぼかしを保持する。文字のない良いフレームはそのまま採用できる。
7. 画像を1440pxと720pxのWebPへ変換する。参照元、動画時刻、プロンプト、結果を `artifacts/travel-archive/image-results/` に記録し、画像ごとの確認を終えてから `complete` にする。
8. `SERIES`、原稿、対応表、検証用の対象数を更新する。字幕・動画・加工前の大きな写真・実験ファイルは `artifacts/` に置き、公開ファイルに混ぜない。

字幕がないタイ編6と高輪は、本人の公開動画の日本語自動字幕を補助資料にした。ホーチミンセカンド1は公開版から約90秒が削除されているため、保存版のタイムコードへのリンクを載せない。

## 再生成と確認

公開原稿から再生成するだけなら、元のドライブや画像生成サービスは不要。追加分は記事ごとの `publishedOn` に実際の公開日を記録する。

```powershell
python scripts/build_travel_articles.py --strict
python scripts/build_seo.py
python scripts/verify_travel_articles.py
python scripts/verify_seo.py
```

作業中の原稿・画像台帳を取り込むときだけ `--refresh` を使う。初回公開日を確定するときは `--refresh --date YYYY-MM-DD --strict` を指定する。過去記事の公開日を動画公開日に置き換えない。

`build_seo.py` は既存サイトの公開画像パックもチェックサム付きで確認する。通信できない環境では `--design-assets` に検証済みの画像パックを指定できる。

本番ビルドのローカル出力先には、リポジトリ外の新しい空フォルダを指定する。

```powershell
python scripts/build_production.py --output <空のビルド専用フォルダ>
python scripts/preview_site.py --root <同じフォルダ> --port 8768
```

記事には本文・画像・YouTube iframeが最初からHTMLにある。ブログの全記事へのリンクもHTMLに残り、JavaScriptは絞り込みだけを補助する。記事は `BlogPosting`（書き手の `Person`、旅先の `Place`、キーワード、読了目安つき）、シリーズ一覧は `CollectionPage` と `ItemList`、ブログトップのQ&Aは `FAQPage`、動画は確認済みの `VideoObject` として出力する。動画の位置には `id="article-video"` を残し、`/videos/` からのリンク先を保つ。

本番ビルドは `/blog/` 配下のすべての個別記事で、前後の記事リンクの下にAdSenseを自動で1枠挿入する。KTV・JTVを扱うブログ記事も含む。

生成物はXML/HTMLサイトマップ、`llms.txt`、出典付き本文の `llms-full.txt`。AI向けテキストは補助資料であり、検索順位やAIでの採用を保証するものではない。[GoogleのAI検索に関する公式説明](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)、[動画の公式ガイド](https://developers.google.com/search/docs/appearance/video)に従い、本文の読み取りやすさ、出典、動画の発見性を優先する。

公開前に、対象記事数、動画ID、写真の所属・寸法、シリーズ連番、ゲームメニュー、スマホ320/375/414/768pxの表示を確認する。push後はGitの到達と本番ページの反映をそれぞれ確認する。
