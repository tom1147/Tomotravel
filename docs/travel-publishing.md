# 旅行記の追加と更新

## データの場所

- `docs/travel-articles.json`：公開動画から書いた旅行記の本文、動画ID、写真、公開日。
- `docs/travel-legacy-early.json`：初期の21本（セブ島の3シリーズ20本とInsta360 X4の記事）。
- `docs/article-titles.json`：全87本の表示タイトル（日本語と英語）と、昼（`day`）か夜（`night`）の見た目。
- `scripts/video_metadata.json`：YouTubeで確認した動画のタイトル、公開日時、長さ。
- `scripts/build_travel_articles.py`：シリーズの名前と説明（`SERIES`）、旅した時期（`TRIPS`）。
- `docs/records/`：元ファイル名、字幕の種類、写真の補修の記録。ページの生成には使わない。

## 文章やタイトルを直す

1. 上のJSONを直す。英語表示の文も直すときは `i18n/en/pages/blog/<記事>.json` を編集する。
2. 内容を大きく直した記事には `modifiedOn`（YYYY-MM-DD）を入れる。入れない限り、記事の更新日は公開日のまま動かない。
3. 作り直して確認する（readmeの「作り直しと確認」）。

タイトルは「地名や店名｜わかること」の形で、40字以内にする。金額は記事に書いてある額だけを使う。

## 元動画から新しく作る

1. 指定フォルダの日本語字幕と完成動画を確認する。翻訳字幕、前回の回想、途中に入った別の動画を区別する。原本は変更しない。
2. 本人のYouTubeのタイトル、内容、長さを照合する。フォルダ名だけで動画を決めない。対応表は `scripts/match_travel_videos.py`。
3. 字幕を通読して時系列の原稿を作る。見積額、単価、会計を混同しない。不明な年、店名、費用を推測で補わない。
4. `scripts/prepare_article_frames.py` で写真の候補を切り出し、原寸で確認する。1本に2〜3枚が目安。
5. 写真を1440pxと720pxのWebPにして `images/travel/<記事>/` に置く。元のプライバシーぼかしは残す。
6. `docs/travel-articles.json` に記事を足し、`publishedOn` に実際の公開日を入れる。`docs/article-titles.json` にタイトルと昼夜を足す。
7. 新しいシリーズなら `SERIES`、`SERIES_EN`、`TRIPS` に加える。旅した時期は、搭乗券や予約、日付のある映像で確かめられたときだけ入れる。
8. 街のページに入れるときは、`scripts/guide_content.py` の `CITY` の `match` を確認する。

記事の下の「この旅で役に立つページ」は、街とテーマから自動で選ばれる。

## 広告

- 本番ビルドは `/blog/` の記事に、Google AdSenseを1枠ずつ自動で入れる（`scripts/blog_ads.py`）。
- 広告リンクのある記事は、冒頭にPRと表示する。ホテルを扱う記事には、Trip.comのPRリンクを1つ入れる。
- ahamoのリンクは、発行されたコードのまま使う（`rel="nofollow"`、計測画像つき）。
