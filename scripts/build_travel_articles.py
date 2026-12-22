"""Render reviewed travel stories; production never needs the source drives.

Use --refresh while editing to freeze research and completed image manifests.
Use --strict before publishing to require every requested article and image.
Then run build_seo.py to refresh the site-wide graph and directories.

Two datasets are rendered with one editorial template:
- docs/travel-articles.json: the stories written from the published videos.
- docs/travel-legacy-early.json: the 21 early articles (Cebu 1st-3rd, Insta360 X4).
Titles and the day/night look come from docs/article-titles.json; the header, footer and
page frame from scripts/site_shell.py.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone, timedelta
import html
import json
import math
from pathlib import Path
import re
from urllib.parse import quote, urlsplit
import zlib

from audit_seo import Document, ORIGIN, ROOT
from site_files import write_text
import site_shell
from site_shell import Words, save_words, title_html

BASE = ROOT / 'artifacts/travel-archive'
DATA = ROOT / 'docs/travel-articles.json'
EARLY = ROOT / 'docs/travel-legacy-early.json'
PUBLISHED = json.loads(DATA.read_text(encoding='utf-8'))['publishedOn'] if DATA.exists() else '2026-10-11'
CHANNEL, X_ACCOUNT = site_shell.CHANNEL, site_shell.X_ACCOUNT
# Searchable titles, their English, and the look (day / night) of every story.
TITLES = json.loads((ROOT / 'docs/article-titles.json').read_text(encoding='utf-8'))
# Collects Japanese -> English pairs for text added by this script.
T = Words('ja')
# When each journey took place, only where a boarding pass, booking or dated clip confirms it.
TRIPS = {'hochiminh': ('2025年6月', 'June 2025'), 'hochiminh2': ('2025年8〜9月', 'August–September 2025'), 'cebu2': ('2025年1月', 'January 2025'),
         'cebu3': ('2025年5月', 'May 2025'), 'cebu4': ('2025年9月', 'September 2025'), 'manila-cebu': ('2026年1月', 'January 2026'),
         'takanawa': ('2026年4月', 'April 2026'), 'manila2': ('2026年5月', 'May 2026'), 'hanoi-hochiminh': ('2026年8月', 'August 2026'), 'manila3': ('2026年9月', 'September 2026')}
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
HOTELS = 'https://jp.trip.com/?Allianceid=6140254&SID=183273476&trip_sub1=&trip_sub3=D2153692'
AUTHOR_BIO = '30代以上の一人旅をリアルに発信する旅系YouTubeチャンネル＆ブログ。観光だけでなく、移動・物価・食事・夜の遊び・失敗談まで包み隠さず紹介。LCCや日系ホテル、JTVでの出会いなど、無理せず楽しむ“リアルな一人旅”をそのまま届けています。'
# label, country, description
SERIES = {
    'thailand': ('タイ編', 'タイ', 'バンコクからパタヤへ。初めてのタイを、移動も寄り道もそのままに。'),
    'manila': ('マニラ編', 'フィリピン', '初めてのマニラ。街の熱気、ホテル、食事、そして夜の出来事。'),
    'kanazawa': ('金沢編', '日本', '冬の金沢で、市場を歩いてお寿司を食べる。ひとりの時間を楽しむ一日。'),
    'cebu4': ('セブ島フォース編', 'フィリピン', 'また戻ってきたセブ。再会も失敗も、旅の続きを綴ります。'),
    'hochiminh2': ('ホーチミンセカンド編', 'ベトナム', '二度目のホーチミン。歩き慣れた街にも、まだ知らない顔がありました。'),
    'manila-cebu': ('マニラ・セブ最終回編', 'フィリピン', 'マニラからセブへ。ホテル、夜の街、人との出会いをつなぐ旅。'),
    'takanawa': ('高輪ゲートウェイ編', '日本', '新しい東京の街を歩く。高輪ゲートウェイと、その周辺の風景。'),
    'manila2': ('マニラセカンド編', 'フィリピン', '市場へ、マラテへ、夜の街へ。もう少し深くマニラを知る旅。'),
    'manila3': ('マニラサード編', 'フィリピン', '出発前から波乱のひとり旅。三度目のマニラへの道のり。'),
    'hanoi-hochiminh': ('ハノイ・ホーチミン編', 'ベトナム', 'ハノイから始まるベトナムの旅。街歩き、カフェ、夜の出会いを記録します。'),
    'hochiminh': ('ホーチミン編', 'ベトナム', '初めてのホーチミン。空港から市内へ、カフェから夜の街へ。全6回の旅行記。'),
    'cebu1': ('セブ島ファースト編', 'フィリピン', 'マニラ経由で向かった3泊4日のセブ島ひとり旅。お金のトラブル、マンゴーストリートの夜、ルーフトップバー、初めてのJTVやローカルプールまで、英語が苦手なともが動画を撮り始めた最初の旅です。'),
    'cebu2': ('セブ島セカンド編', 'フィリピン', '往復29,400円の直行便で、ふたたびセブへ。東横インセブを拠点に、シヌログ期間の街とJTV、マッサージ、ITパークを歩いた2泊4日。飲みすぎの失敗から帰国便の大惨事まで、全8回の記録です。'),
    'cebu3': ('セブ島サード編', 'フィリピン', '通称「夢の島編」。JTVで出会ったAYAさんと再会し、ベイフロントホテルを拠点にデートを重ねたセブ島の旅です。プールやマッサージ、選挙期間の禁酒令、マクタン空港での別れまでを6回で。'),
    'gear': ('旅の機材', '旅の機材', '旅の撮影に使っている機材のレビューと使い方。'),
}
SERIES_EN = {'thailand': 'Thailand', 'manila': 'Manila, trip 1', 'kanazawa': 'Kanazawa', 'cebu4': 'Cebu, trip 4', 'hochiminh2': 'Ho Chi Minh City, trip 2', 'manila-cebu': 'Manila and Cebu',
             'takanawa': 'Takanawa Gateway', 'manila2': 'Manila, trip 2', 'manila3': 'Manila, trip 3', 'hanoi-hochiminh': 'Hanoi and Ho Chi Minh City', 'hochiminh': 'Ho Chi Minh City, trip 1',
             'cebu1': 'Cebu, trip 1', 'cebu2': 'Cebu, trip 2', 'cebu3': 'Cebu, trip 3', 'gear': 'Travel gear'}
# Series without their own collection page; the story links back to the blog instead.
NO_HUB = {'gear'}
COUNTRIES = ['フィリピン', 'ベトナム', 'タイ', '日本']
# Scenic, place-defining photos for the destination directory on the blog index.
COVERS = {'フィリピン': ('manila-cebu-01', 3), 'ベトナム': ('hochiminh2-07', 1), 'タイ': ('thailand-04', 1), '日本': ('kanazawa-01', 1)}
TOPICS = [('walk', '街歩き'), ('hotel', 'ホテル'), ('food', '食事・カフェ'), ('night', '夜の街'), ('tips', '移動・旅のメモ')]


def esc(value):
    return html.escape(str(value), quote=True)


def plain(markup):
    return html.unescape(re.sub(r'<[^>]+>', '', markup)).strip()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def save_json(path, value):
    write_text(path, json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def japan_date(value):
    # Python before 3.11 does not read a trailing Z; YouTube metadata may use it.
    return datetime.fromisoformat(re.sub(r'Z$', '+00:00', value)).astimezone(timezone(timedelta(hours=9))).date().isoformat()


def hub_path(series):
    return 'blog/hochiminh.html' if series == 'hochiminh' else f'blog/series-{series}.html'


def route(file):
    return '/' + file.removesuffix('.html')


def clock(seconds):
    seconds = int(float(seconds))
    return f'{seconds // 60:02}:{seconds % 60:02}'


def duration_clock(value):
    parts = re.fullmatch(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', value)
    h, m, s = [int(x or 0) for x in parts.groups()]
    return clock(h * 3600 + m * 60 + s)


def refresh():
    inventory = read_json(BASE / 'inventory.json')
    videos = read_json(BASE / 'youtube-metadata.json')
    rows = []
    for item in inventory:
        editorial = BASE / 'editorial' / (item['slug'] + '.json')
        if not editorial.exists():
            continue
        draft = read_json(editorial)
        images_file = BASE / 'image-results' / (item['slug'] + '.json')
        photos = read_json(images_file) if images_file.exists() else {'images': [], 'status': 'pending', 'heroIndex': 1}
        # Keep local source paths and editor-only cautions out of the public dataset.
        fields = ['slug', 'summary', 'lead', 'recordedOn', 'location', 'themes', 'keyFacts', 'sections', 'closing']
        row = {key: draft.get(key) for key in fields}
        if 'publishedOn' in draft:
            row['publishedOn'] = draft['publishedOn']
        row.update({key: item[key] for key in ['series', 'episode', 'youtubeId', 'youtubeTitle', 'uploadDate']})
        row.update({'file': f"blog/{item['slug']}.html", 'duration': videos[item['youtubeId']]['duration'],
                    'images': [{k: im[k] for k in ['index', 'sectionId', 'time', 'output', 'width', 'height', 'alt', 'processing'] if k in im}
                               for im in photos['images']], 'heroIndex': photos.get('heroIndex', 1), 'imageStatus': photos['status'],
                    'subtitleSource': item.get('subtitleSource', 'local-japanese-subtitles'), 'skipChapterTimes': item['slug'] == 'hochiminh2-01'})
        rows.append(row)
    # Keep articles added after the source archive was frozen.
    if DATA.exists():
        saved = {row['slug']: row for row in read_json(DATA)['articles']}
        for row in rows:
            saved[row['slug']] = {**saved.get(row['slug'], {}), **row}
        rows = list(saved.values())
    save_json(DATA, {'publishedOn': PUBLISHED, 'articles': rows})
    # Merge rather than replace metadata used by the existing Cebu/store pages.
    existing = read_json(ROOT / 'scripts/video_metadata.json')
    for vid, info in videos.items():
        existing[vid] = {key: info[key] for key in ['title', 'uploadDate', 'duration']}
        existing[vid].update({'source': f'https://www.youtube.com/watch?v={vid}', 'checkedOn': info.get('checkedOn', '2026-10-11')})
    save_json(ROOT / 'scripts/video_metadata.json', existing)
    return rows


def title_of(row):
    return TITLES.get(row['slug'], {}).get('ja') or row['youtubeTitle']


def published_of(row):
    return row.get('publishedOn') or PUBLISHED


def modified_of(row):
    return row.get('modifiedOn') or published_of(row)


def dotted(value):
    return value[:10].replace('-', '.')


def country_of(row):
    return '日本' if row['slug'] == 'manila-cebu-11' else SERIES[row['series']][1]


def seconds_of(value):
    if not value:
        return 0
    h, m, s = [int(x or 0) for x in re.fullmatch(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', value).groups()]
    return h * 3600 + m * 60 + s


def story_text(row):
    parts = [plain(row.get('leadHtml') or '')] + list(row.get('lead') or [])
    for sec in row['sections']:
        parts += [sec['title']] + (sec.get('paragraphs') or [plain(sec.get('legacyHtml') or '')])
    return ''.join(parts + list(row.get('closing') or []))


def reading_minutes(row):
    # Japanese prose reads at roughly 500 characters a minute.
    return max(1, math.ceil(len(re.sub(r'\s+', '', story_text(row))) / 500))


def hub_url(series):
    return '/blog' if series in NO_HUB else route(hub_path(series))


def series_rows(rows, series):
    return sorted([r for r in rows if r['series'] == series], key=lambda r: r['episode'])


def series_order(rows):
    """Newest journey first, by the latest video or article in each series."""
    latest = {}
    for r in rows:
        stamp = (r.get('uploadDate') or published_of(r))[:10]
        latest[r['series']] = max(latest.get(r['series'], ''), stamp)
    return sorted(latest, key=lambda s: (s not in NO_HUB, latest[s]), reverse=True)


def shell(title, description, body, rows, *, series='', page_type='article', image='', file='blog.html', row=None, mood='day'):
    meta = [f'<meta name="travel-page-type" content="{page_type}">']
    if series and series not in NO_HUB:
        meta.append(f'<meta name="travel-series-name" content="{SERIES[series][0]}"><meta name="travel-series-url" content="{ORIGIN + hub_url(series)}">')
    if series:
        meta.append(f'<meta name="travel-series-key" content="{series}">')
        if not row:
            meta.append(f'<meta name="travel-country" content="{esc(SERIES[series][1])}">')
    published, modified = (published_of(row), modified_of(row)) if row else (PUBLISHED, max([PUBLISHED] + [published_of(r) for r in rows if not series or r['series'] == series]))
    if row:
        keywords = list(dict.fromkeys([SERIES[series][1], *[t for t in re.split(r'[・／/、,]', row['location']) if t], *(row.get('tags') or [])]))
        meta.append(f'<meta name="travel-location" content="{esc(row["location"])}"><meta name="travel-country" content="{esc(country_of(row))}">'
                    f'<meta name="travel-reading-minutes" content="{reading_minutes(row)}"><meta name="travel-keywords" content="{esc(", ".join(k for k in keywords if k != "旅の機材"))}">')
    if row and row.get('youtubeId'):
        meta.append('<link rel="preconnect" href="https://www.youtube.com"><link rel="preconnect" href="https://i.ytimg.com" crossorigin>')
    return site_shell.page(path=route(file), title=title, description=description, body=body, mood=mood, current='blog', image=image, kind=page_type,
                           words=T, head=''.join(meta), published=published, modified=modified, pages_css=False, wrap=False)


def hero(row):
    return next((im for im in row['images'] if im['index'] == row['heroIndex']), next(iter(row['images']), None))


def image_tag(im, eager=False, sizes='(min-width: 1100px) 1060px, 94vw', editorial=True, alt=None):
    src = '/' + im['output'].lstrip('/')
    small = src.removesuffix('.webp') + '-720.webp'
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    alt = im['alt'] if alt is None else alt
    return f'<img {"data-editorial-image " if editorial else ""}src="{esc(src)}" srcset="{esc(small)} 720w, {esc(src)} {im["width"]}w" sizes="{sizes}" width="{im["width"]}" height="{im["height"]}" alt="{esc(alt)}" {loading} decoding="async">'


def video(row):
    vid, title = row['youtubeId'], row['youtubeTitle']
    pic = hero(row)
    length = duration_clock(row['duration']) if row.get('duration') else ''
    poster = (f'<button class="video-poster" type="button" data-play-video hidden aria-label="YouTubeで本編を再生：{esc(title)}">{image_tag(pic, eager=True)}<span class="play-symbol" aria-hidden="true">▶</span><span class="poster-label">この旅を動画で見る<span>{length}</span></span></button>') if pic else ''
    return f'''<section class="travel-video travel-shell" id="article-video" aria-label="この旅行記のYouTube動画" data-youtube-id="{vid}"><div class="video-ratio"><iframe src="https://www.youtube.com/embed/{vid}?rel=0" title="{esc(title)}" width="1280" height="720" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>{poster}</div><div class="video-foot"><span>とも旅ちゃんねる · 本編動画</span><a href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener noreferrer" data-video-id="{vid}" data-video-platform="youtube">YouTubeで見る ↗</a></div></section>'''


def time_link(row, seconds, label='動画のこの場面'):
    if seconds is None or row.get('skipChapterTimes'):
        return ''
    return f'<a class="chapter-link" href="https://www.youtube.com/watch?v={row["youtubeId"]}&amp;t={int(float(seconds))}s" target="_blank" rel="noopener noreferrer">{label} {clock(seconds)} ↗</a>'


def contents(row):
    items = []
    for i, s in enumerate(row['sections'], 1):
        subs = s.get('subheads') or []
        nested = ('<ol>' + ''.join(f'<li><a href="#{esc(h["id"])}">{esc(h["title"])}</a></li>' for h in subs) + '</ol>') if len(subs) > 1 else ''
        items.append(f'<li><a href="#{esc(s["id"])}"><span>{i:02}</span>{esc(s["title"])}</a>{nested}</li>')
    return '<ol>' + ''.join(items) + '</ol>'


def facts_box(row):
    facts = ''.join(f'<div><dt>{esc(f["label"])}</dt><dd>{esc(f["value"])} {time_link(row, f.get("sourceTime"), "出典")}</dd></div>' for f in (row.get('keyFacts') or []))
    if not facts:
        return ''
    return f'<section class="trip-facts" aria-labelledby="facts-title"><h2 id="facts-title">今回の旅のメモ</h2><dl>{facts}</dl><p>料金・設備・利用条件は動画撮影時の記録です。</p></section>'


def trip_time(row):
    """(label, value) pairs: the journey's own date when it is confirmed, else the video's month."""
    if row['series'] in TRIPS and row['slug'] != 'manila-cebu-11':
        return ('旅した時期', 'Trip'), TRIPS[row['series']]
    if row.get('uploadDate'):
        year, month, _ = japan_date(row['uploadDate']).split('-')
        return ('動画の公開', 'Video published'), (f'{year}年{int(month)}月', f'{MONTHS[int(month) - 1]} {year}')
    return None


def story_meta(row):
    when = trip_time(row)
    items = [f'<li><span>{T(*when[0])}</span><b>{T(*when[1])}</b></li>' if when else '',
             f'<li><span>公開</span><time datetime="{published_of(row)}">{dotted(published_of(row))}</time></li>',
             f'<li><span>旅先</span><b>{esc(row["location"])}</b></li>',
             f'<li><span>読了</span><b>約{reading_minutes(row)}分</b></li>']
    if not when:
        items = items[1:]
    if row.get('duration'):
        items.append(f'<li><span>動画の長さ</span><b>{duration_clock(row["duration"])}</b></li>')
    return '<ul class="story-meta" aria-label="記事の情報">' + ''.join(items) + '</ul>'


def share(row):
    url = quote(ORIGIN + route(row['file']), safe='')
    text = quote(title_of(row) + ' | とも旅ちゃんねる', safe='')
    return (f'<div class="share-line" aria-label="この記事をシェア"><span class="share-label">SHARE</span>'
            f'<a href="https://twitter.com/intent/tweet?url={url}&amp;text={text}" target="_blank" rel="noopener noreferrer">Xでポスト</a>'
            f'<a href="https://social-plugins.line.me/lineit/share?url={url}" target="_blank" rel="noopener noreferrer">LINEで送る</a>'
            f'<a href="https://www.facebook.com/sharer/sharer.php?u={url}" target="_blank" rel="noopener noreferrer">Facebookでシェア</a>'
            f'<button type="button" data-copy-link>記事リンクをコピー</button><span data-copy-status role="status" aria-live="polite"></span></div>')


def author_card():
    return f'''<section class="author-card" aria-labelledby="author-title"><img src="/images/tomoicon-192.webp" width="72" height="72" alt="" loading="lazy" decoding="async"><div><h2 id="author-title">{T('書いた人：とも', 'Written by Tomo')}</h2><p>{AUTHOR_BIO}</p><p class="author-links"><a href="{CHANNEL}" target="_blank" rel="noopener noreferrer me">YouTube ↗</a><a href="{X_ACCOUNT}" target="_blank" rel="noopener noreferrer me">X ↗</a><a href="/about">プロフィール</a></p></div></section>'''


def thumb(row, sizes='(min-width:1100px) 360px, (min-width:650px) 46vw, 92vw'):
    pic = hero(row)
    if pic:
        return image_tag(pic, sizes=sizes, editorial=False, alt='')
    return f'<span class="post-image-text"><b>{esc(SERIES[row["series"]][0])}</b><span>{esc(", ".join((row.get("tags") or [])[:1]))}</span></span>'


def card(row, heading='h3', kicker=True, cls='post-card'):
    label = SERIES[row['series']][0]
    number = f'<span class="post-number">{row["episode"]:02}</span>' if row['series'] not in NO_HUB else ''
    when = trip_time(row)
    if when and when[0][0] == '旅した時期':
        stamp = T(when[1][0] + 'の旅', 'Trip: ' + when[1][1])
    else:
        stamp = f'動画公開 {japan_date(row["uploadDate"]).replace("-", ".")}' if row.get('uploadDate') else f'記事公開 {dotted(published_of(row))}'
    kick = f'<p class="post-kicker">{label} · 第{row["episode"]}回</p>' if kicker and row['series'] not in NO_HUB else (f'<p class="post-kicker">{label}</p>' if kicker else '')
    return (f'''<article class="{cls}" data-topics="{' '.join(row['themes'])}" data-country="{country_of(row)}" data-series="{row['series']}">'''
            f'''<a class="post-image" href="{route(row['file'])}" tabindex="-1" aria-hidden="true">{thumb(row)}{number}</a>'''
            f'''<div class="post-copy">{kick}<{heading}><a href="{route(row['file'])}">{title_html(title_of(row))}</a></{heading}><p>{esc(row['summary'])}</p>'''
            f'''<p class="post-meta"><small>{stamp}</small><small>約{reading_minutes(row)}分</small></p></div></article>''')


def related(row, rows):
    """Three stories from other journeys: same destination first, then shared themes and recency."""
    def score(other):
        same_country = country_of(other) == country_of(row)
        shared = len(set(other['themes']) & set(row['themes']))
        # A stable per-pair order spreads links across the archive instead of repeating one story.
        return (same_country, shared, zlib.crc32((row['slug'] + '>' + other['slug']).encode()))
    pool = [r for r in rows if r['series'] != row['series'] and r['series'] not in NO_HUB]
    picks, used = [], set()
    for other in sorted(pool, key=score, reverse=True):
        if other['series'] in used:
            continue
        picks.append(other)
        used.add(other['series'])
        if len(picks) == 3:
            break
    return f'''<section class="related-stories travel-shell" aria-labelledby="related-title"><div class="index-section-heading"><div><h2 id="related-title">あわせて読みたい旅</h2></div><a href="/blog#articles">すべての旅行記 →</a></div><div class="article-grid">{''.join(card(r, cls='teaser-card') for r in picks)}</div></section>'''


def guide_links(row):
    """Practical pages that answer the questions a reader of this story is likely to have."""
    from guide_content import CITY, GUIDES
    from ktv_content import DETAIL
    guides = {g['slug']: g for g in GUIDES}
    night = 'night' in row['themes']
    links = []
    for shop in DETAIL.values():
        if shop['slug'] == row['slug']:
            links.append(('/ktv/' + shop['file'][4:-5], T(shop['h1'] + 'の料金と行き方', shop['h1'] + ': prices and directions')))
    city = next((k for k, v in CITY.items() if v['match'](row['slug'])), '')
    if city:
        picks = [g['slug'] for g in GUIDES if row['slug'] in g['articles']]
        picks += CITY[city]['night'][:1] if night else []
        picks += [s for s in CITY[city]['guides'] if s != 'travel-prep']
        for slug in dict.fromkeys(picks):
            links.append(('/guide/' + slug, T(*guides[slug]['short'])))
        if city == 'manila' and night:
            links.append(('/ktv/indexktv', T('マラテKTV・JTVマップ', 'Malate KTV and JTV map')))
        name = {k: (ja, en) for k, ja, en in site_shell.CITIES}[city]
        links = links[:3] + [('/guide/' + city, T(name[0] + '一人旅ガイド', name[1] + ' solo travel guide'))]
    elif row['series'] in NO_HUB:
        links.append(('/guide/travel-prep', T('旅の準備', 'Before you go')))
    if not links:
        return ''
    rows = ''.join(f'<li><a href="{href}">{text}</a></li>' for href, text in links)
    hotel = ''
    if has_hotel_link(row):
        hotel = (f'<p class="story-pr"><span class="story-pr-label">PR</span><span>{T("同じエリアの宿を探す", "Find a room in the same area")}</span>'
                 f'<a class="story-pr-link" href="{esc(HOTELS)}" target="_blank" rel="nofollow noopener noreferrer sponsored">{T("Trip.comで見る ↗", "Search Trip.com ↗")}</a></p>')
    return f'<section class="story-guides" aria-labelledby="guides-title"><h2 id="guides-title">{T("この旅で役に立つページ", "Useful pages for this trip")}</h2><ul>{rows}</ul>{hotel}</section>'


def has_hotel_link(row):
    return 'hotel' in row['themes'] and row['series'] not in NO_HUB and country_of(row) != '日本'


def next_links(row, siblings, seq):
    links = []
    for pos, name, rel in [(seq - 1, '← 前の旅', 'prev'), (seq + 1, '次の旅 →', 'next')]:
        if 0 <= pos < len(siblings):
            other = siblings[pos]
            pic = hero(other)
            img = image_tag(pic, sizes='160px', editorial=False, alt='') if pic else ''
            links.append(f'<a href="{route(other["file"])}" rel="{rel}" class="is-{rel}">{img}<span><small>{name} · 第{other["episode"]}回</small><b>{title_html(title_of(other))}</b></span></a>')
    return f'<nav class="story-next" aria-label="前後の記事">{"".join(links)}</nav>' if links else ''


def article(row, rows):
    label = SERIES[row['series']][0]
    siblings = series_rows(rows, row['series'])
    seq = next(i for i, r in enumerate(siblings) if r['slug'] == row['slug'])
    hub = hub_url(row['series'])
    crumb_series = f'<a href="{hub}">{label}</a><span>/</span><span>第{row["episode"]}回</span>' if row['series'] not in NO_HUB else f'<span>{label}</span>'
    if row.get('legacyKind') == 'early':
        byline = '旅の動画と体験をもとに執筆'
    elif row.get('recordedOn'):
        byline = ('2日目の記録' if row['slug'] == 'manila3-01' else '撮影') + f' <time datetime="{row["recordedOn"]}">{dotted(row["recordedOn"])}</time>'
    else:
        byline = '動画をもとにした旅の記録'
    pr = '<p class="pr-disclosure"><span>PR</span>この記事にはプロモーションリンクが含まれます。</p>' if row.get('hasPromotion') or has_hotel_link(row) else ''
    mast = f'''<header class="story-opening travel-shell"><nav class="travel-breadcrumb" aria-label="パンくず"><a href="/">ホーム</a><span>/</span><a href="/blog">ブログ</a><span>/</span>{crumb_series}</nav><div class="opening-grid"><div><h1>{title_html(title_of(row))}</h1></div><div class="opening-note"><p class="standfirst">{esc(row['summary'])}</p><div class="story-byline"><img src="/images/tomoicon-96.webp" alt="" width="36" height="36"><span><a href="/about">とも / Tomo</a><small>{byline}</small></span></div></div></div>{story_meta(row)}</header>'''
    intro = row.get('leadHtml') or ''.join(f'<p>{esc(p)}</p>' for p in row.get('lead') or [])
    body = []
    for i, section in enumerate(row['sections'], 1):
        if section.get('legacyHtml'):
            # Wide tables scroll inside their own box on phones.
            markup = re.sub(r'(?<!<div class="story-table">)<table>(.*?)</table>', r'<div class="story-table"><table>\1</table></div>', section['legacyHtml'], flags=re.S)
        else:
            markup = time_link(row, section.get('start'))
            for n, p in enumerate(section['paragraphs']):
                markup += f'<p>{esc(p)}</p>'
                if n == 0:
                    for im in row['images']:
                        if im.get('sectionId') == section['id']:
                            markup += f'<figure class="story-photo">{image_tag(im, sizes="(min-width:1100px) 760px, 94vw")}<figcaption>{esc(im["alt"])} {time_link(row, im.get("time"), "動画")}</figcaption></figure>'
        body.append(f'<section class="story-section" id="{esc(section["id"])}"><p class="section-number" aria-hidden="true">{i:02}</p><h2>{esc(section["title"])}</h2>{markup}</section>')
    closing = '<section class="story-section closing"><h2>この旅を振り返って</h2>' + ''.join(f'<p>{esc(p)}</p>' for p in row['closing']) + '</section>' if row.get('closing') else ''
    if row.get('legacyKind') == 'early':
        video_line = f'<p>動画：<a href="https://www.youtube.com/watch?v={row["youtubeId"]}" target="_blank" rel="noopener noreferrer">{esc(row["youtubeTitle"])}</a>（動画公開 {japan_date(row["uploadDate"]).replace("-", ".")}）</p>' if row.get('youtubeId') and row.get('uploadDate') else ''
        source = f'''<section class="story-source" aria-label="この記事について"><h2>この記録について</h2><p>Tomoが自分の旅の動画と体験をもとに書いた記録です。料金・営業状況・感想は訪問時のものです。</p>{video_line}<p>記事公開 <time datetime="{published_of(row)}">{dotted(published_of(row))}</time> · 書き手 <a href="/about">とも / Tomo</a></p></section>'''
    else:
        source_note = '日本語字幕・本編映像' if row.get('subtitleSource') != 'official-youtube-auto-ja' else '本編映像・YouTubeの日本語自動字幕'
        source = f'''<section class="story-source" aria-label="記事と写真の出典"><h2>この記録について</h2><p>{source_note}をもとに、Tomoの旅を時系列でまとめました。感想や料金は訪問時のものです。写真は本編から切り出し、一部はAIによる画像補修で国旗・字幕・テロップを除去しています。元映像のプライバシー保護のぼかしは維持しています。</p><p>出典：<a href="https://www.youtube.com/watch?v={row['youtubeId']}" target="_blank" rel="noopener noreferrer">{esc(row['youtubeTitle'])}</a>（動画公開 {japan_date(row['uploadDate']).replace('-', '.')}）</p><p>記事公開・更新 <time datetime="{published_of(row)}">{dotted(published_of(row))}</time> · 書き手 <a href="/about">とも / Tomo</a></p></section>'''
    if row['series'] in NO_HUB:
        rail_series = ''
    else:
        series_links = ''.join(f'<a href="{route(s["file"])}"{" aria-current=page" if s["slug"] == row["slug"] else ""}>第{s["episode"]}回</a>' for s in siblings)
        rail_series = f'<div class="rail-series"><h2><a href="{hub}">{label}</a></h2><nav aria-label="シリーズの各回">{series_links}</nav><a class="rail-all" href="{hub}">シリーズ一覧へ →</a></div>'
    toc = f'<details class="mobile-contents"><summary>この記事の目次</summary>{contents(row)}</details>' if row['sections'] else ''
    rail_toc = f'<nav class="desktop-contents" aria-label="この記事の目次"><h2>この記事の目次</h2>{contents(row)}</nav>' if row['sections'] else ''
    player = video(row) if row.get('youtubeId') else ''
    page = f'''<div class="reading-progress" aria-hidden="true"><span></span></div><main id="main-content" class="article-main" tabindex="-1">{mast}{player}<div class="reading-grid travel-shell"><article class="story-prose">{pr}<div class="story-intro">{intro}</div>{facts_box(row)}{toc}{''.join(body)}{closing}{guide_links(row)}{source}{share(row)}{author_card()}{next_links(row, siblings, seq)}</article><aside class="story-rail"><div class="rail-sticky">{rail_toc}{rail_series}<a class="rail-game" href="/games/">旅の合間に、ゲームでひと休み ↗</a></div></aside></div>{related(row, rows)}</main>'''
    pic = hero(row)
    write_text(ROOT / row['file'], shell(title_of(row), row['summary'], page, rows, series=row['series'], image=pic['output'] if pic else '', file=row['file'], row=row, mood=TITLES[row['slug']]['mood']))


def total_clock(rows):
    seconds = sum(seconds_of(r.get('duration')) for r in rows)
    hours, minutes = divmod(round(seconds / 60), 60)
    return f'約{hours}時間{minutes}分' if hours else f'約{minutes}分'


def series_hub(series, group, rows):
    label, country, description = SERIES[series]
    path = hub_path(series)
    photo = hero(group[0]) or next((hero(r) for r in group if hero(r)), None)
    uploads = sorted(japan_date(r['uploadDate']) for r in group if r.get('uploadDate'))
    span = (dotted(uploads[0])[:7] + (' – ' + dotted(uploads[-1])[:7] if uploads[-1][:7] != uploads[0][:7] else '')) if uploads else ''
    facts = [('旅先', country), ('記事', f'全{len(group)}回'), ('動画の長さ', f'合計 {total_clock(group)}')]
    if span:
        facts.append(('動画公開', span))
    facts_html = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in facts)  # dd values are whole units for i18n
    others = [s for s in series_order(rows) if s != series and s not in NO_HUB]
    others.sort(key=lambda s: SERIES[s][1] != country)
    more = ''.join(f'<a href="{hub_url(s)}"><small>{SERIES[s][1]}</small><span>{SERIES[s][0]}</span><b aria-hidden="true">→</b></a>' for s in others[:6])
    page = f'''<main id="main-content" class="series-main" tabindex="-1"><div class="travel-shell"><nav class="travel-breadcrumb" aria-label="パンくず"><a href="/">ホーム</a><span>/</span><a href="/blog">ブログ</a><span>/</span><span>{label}</span></nav><header class="collection-opening"><div><h1>{label}</h1><p class="collection-lede">{description}</p><dl class="collection-facts">{facts_html}</dl><a class="collection-start" href="{route(group[0]['file'])}">第1回から読む →</a></div><figure>{image_tag(photo, eager=True, sizes="(min-width:1100px) 560px, 92vw", editorial=False) if photo else ''}</figure></header><section class="episode-list" aria-labelledby="episodes-title"><div class="index-section-heading"><h2 id="episodes-title">{label}の記事一覧</h2></div><div class="article-grid is-series">{''.join(card(row, kicker=False) for row in group)}</div></section><section class="series-more" aria-labelledby="more-title"><div class="index-section-heading"><h2 id="more-title">ほかの旅も読む</h2><a href="/blog#series">シリーズ一覧 →</a></div><nav class="series-more-links" aria-label="ほかのシリーズ">{more}</nav></section></div></main>'''
    write_text(ROOT / path, shell(T(label + '｜動画と写真で読む旅行記', SERIES_EN[series] + ': stories, videos and photos'), description, page, rows, series=series, page_type='series', image=photo['output'] if photo else '', file=path))


def blog_faq(rows, order):
    countries = [c for c in COUNTRIES if any(country_of(r) == c and r['series'] not in NO_HUB for r in rows)]
    places = {'フィリピン': 'フィリピン（マニラ・セブ島）', 'ベトナム': 'ベトナム（ハノイ・ホーチミン）', 'タイ': 'タイ（バンコク・パタヤ）', '日本': '日本（金沢・高輪ゲートウェイ）'}
    trips = len([s for s in order if s not in NO_HUB])
    stories = len([r for r in rows if r['series'] not in NO_HUB])
    qa = [
        ('とも旅ちゃんねるのブログでは、どこの旅行記が読めますか？',
         f'{"、".join(places[c] for c in countries)}の旅行記を、{trips}シリーズ・{stories}本掲載しています。どの記事も、本人が撮影したYouTube動画と写真をもとにした体験記です。'),
        ('記事に書かれた料金やお店の情報は、いつの時点のものですか？',
         '料金・営業時間・設備・利用条件は、すべて撮影時点の記録です。各記事に動画の公開日と記事の公開日を記載しています。お店の営業や価格は変わるため、訪問前に最新の情報を確認してください。'),
        ('記事は誰が書いていますか？',
         'ひとり旅を発信するYouTubeチャンネル「とも旅ちゃんねる」のTomo（とも）が、自分の旅の動画と体験をもとに書いています。うまくいったことだけでなく、失敗やトラブルもそのまま記録しています。'),
        ('どの記事から読めばいいですか？',
         '旅先ごとのシリーズを第1回から順に読むと、出発から帰国までの流れがわかります。街歩き・ホテル・食事・夜の街・移動などのテーマや、地名・店名でも記事を探せます。'),
    ]
    items = ''.join(f'<details class="faq-item"><summary>{esc(q)}</summary><div class="faq-answer"><p>{esc(a)}</p></div></details>' for q, a in qa)
    return f'<section class="blog-faq" aria-labelledby="faq-title" data-faq><div class="index-section-heading"><div><h2 id="faq-title">このブログについて</h2></div></div><div class="faq-list">{items}</div></section>'


def blog_index(rows):
    order = series_order(rows)
    trips = [s for s in order if s not in NO_HUB]
    ordered = [r for s in order for r in series_rows(rows, s)]
    count = len(rows)
    featured = next((r for r in rows if r['slug'] == 'takanawa-01' and hero(r)), next(r for r in rows if hero(r)))
    pic = hero(featured)
    latest = sorted([r for r in rows if r.get('uploadDate') and hero(r)], key=lambda r: r['uploadDate'], reverse=True)[:3]
    hours = round(sum(seconds_of(r.get('duration')) for r in rows) / 3600)
    stats = [('記事', f'{count}<small>本</small>'), ('シリーズ', f'{len(trips)}'), ('旅先の国', f'{len([c for c in COUNTRIES if any(SERIES[s][1] == c for s in trips)])}<small>か国</small>'), ('動画の合計', f'約{hours}<small>時間</small>')]
    stats_html = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in stats)
    destinations = []
    for country in COUNTRIES:
        group = [s for s in trips if SERIES[s][1] == country]
        if not group:
            continue
        stories = [r for r in rows if r['series'] in group]
        slug, index = COVERS.get(country, ('', 0))
        pick = next((r for r in rows if r['slug'] == slug), None)
        cover = next((im for im in (pick or {}).get('images', []) if im['index'] == index), None) or hero(next(r for r in series_rows(rows, group[0]) if hero(r)))
        links = ''.join(f'<li><a href="{hub_url(s)}"><span>{SERIES[s][0]}</span><small>{len(series_rows(rows, s)):02}記事</small></a></li>' for s in group)
        destinations.append(f'''<article class="destination"><div class="destination-cover">{image_tag(cover, sizes="(min-width:1100px) 280px, (min-width:650px) 46vw, 92vw", editorial=False, alt='')}<p>{country}</p></div><div class="destination-body"><p class="destination-count">{len(group)}シリーズ · {len(stories)}記事</p><ul>{links}</ul><button type="button" class="destination-filter" data-filter-country="{country}">{country}の記事をすべて見る ↓</button></div></article>''')
    gear = [r for r in rows if r['series'] in NO_HUB]
    gear_link = ''.join(f'<a class="gear-link" href="{route(r["file"])}"><small>{SERIES[r["series"]][0]}</small><span>{esc(title_of(r))}</span><b aria-hidden="true">→</b></a>' for r in gear)
    topic_buttons = ''.join(f'<button type="button" data-filter-topic="{key}" aria-pressed="{str(key == "all").lower()}">{label}</button>' for key, label in [('all', 'すべて')] + TOPICS)
    # Explicit values keep filtering working when the visible option text is translated.
    country_options = ''.join(f'<option value="{c}">{c}</option>' for c in COUNTRIES) + '<option value="旅の機材">旅の機材</option>'
    latest_html = ''.join(card(r, cls='teaser-card') for r in latest)
    page = f'''<main id="main-content" class="blog-main" tabindex="-1"><header class="blog-opening travel-shell"><div class="blog-intro"><h1>ひとりで歩く。<br>その街を、知る。</h1><p>タイ、ベトナム、フィリピン。そして日本。<br>食事も、移動も、夜の街も。動画と写真で読む、ともの旅。</p><dl class="blog-stats">{stats_html}</dl><a class="collection-start" href="#articles">{count}本の記事を読む ↓</a></div><a class="blog-feature" href="{route(featured['file'])}">{image_tag(pic, eager=True, sizes="(min-width:1100px) 700px, 94vw", editorial=False)}<span><small>{SERIES[featured['series']][0]} · 第{featured['episode']}回</small><span class="feature-title">{title_html(title_of(featured))}</span><b aria-hidden="true">↗</b></span></a></header><section class="latest-stories travel-shell" aria-labelledby="latest-title"><div class="index-section-heading"><div><h2 id="latest-title">新着の旅行記</h2></div><p>動画公開が新しい順</p></div><div class="article-grid">{latest_html}</div></section><section id="series" class="destination-directory travel-shell" aria-labelledby="series-title"><div class="index-section-heading"><div><h2 id="series-title">旅先とシリーズから選ぶ</h2></div><p>旅の始まりから、順番に。</p></div><div class="destination-grid">{''.join(destinations)}</div>{gear_link}</section><section id="articles" class="archive-section travel-shell" aria-labelledby="articles-title"><div class="index-section-heading"><div><h2 id="articles-title">すべての旅行記</h2></div></div><form class="archive-search" role="search"><label for="travel-query">記事を探す</label><input id="travel-query" type="search" placeholder="地名・お店・気になること" autocomplete="off"><label class="country-label" for="travel-country">旅先</label><select id="travel-country"><option value="all">すべての旅先</option>{country_options}</select><button type="reset">リセット</button></form><div class="topic-filters" role="group" aria-label="記事のテーマ">{topic_buttons}</div><p class="archive-status" role="status" aria-live="polite">{count}件の記事</p><div class="article-grid">{''.join(card(r) for r in ordered)}</div><p class="archive-empty" hidden>該当する記事がありません。地名やテーマを変えて探してみてください。</p><div class="archive-more" hidden><button type="button" data-show-more>続きを表示 ↓</button></div></section><div class="travel-shell blog-closing">{blog_faq(rows, order)}{author_card()}</div></main>'''
    write_text(ROOT / 'blog.html', shell(T('旅ブログ｜タイ・ベトナム・フィリピン・日本のひとり旅', 'Travel blog: solo trips in Thailand, Vietnam, the Philippines and Japan'), 'とも旅ちゃんねるの旅行記。タイ、マニラ、セブ、ホーチミン、ハノイ、金沢、高輪ゲートウェイを、本人の動画と写真で紹介。旅先・シリーズ・テーマから記事を探せます。', page, rows, page_type='index', image=pic['output'], file='blog.html'))


def full_text(rows):
    def readable_legacy(markup):
        markup = re.sub(r'<(?:figure|div class="story-pr)\b.*?</(?:figure|div)>', '', markup, flags=re.S)
        markup = re.sub(r'</(?:p|figcaption|tr|h[1-6]|li|blockquote)>', '\n\n', markup)
        markup = re.sub(r'<li\b[^>]*>', '- ', markup)
        markup = re.sub(r'</(?:td|th)>', ' | ', markup)
        return plain(markup)
    output = ['# とも旅ちゃんねる — 旅行記本文', '',
              '> ひとり旅の体験記の本文です。営業時間・価格・設備は撮影時点の記録です。各記事のURL、出典動画、公開日を併記しています。引用・要約する場合は記事URLを出典として示してください。', '']
    for series in series_order(rows):
        for row in series_rows(rows, series):
            output += ['## ' + title_of(row), '', '記事: ' + ORIGIN + route(row['file']),
                       'シリーズ: ' + SERIES[row['series']][0] + ('' if row['series'] in NO_HUB else f' 第{row["episode"]}回'),
                       '旅先: ' + row['location'], '書き手: とも / Tomo（とも旅ちゃんねる）']
            if row.get('youtubeId'):
                output.append('出典動画: https://www.youtube.com/watch?v=' + row['youtubeId'])
            if row.get('uploadDate'):
                output.append('動画公開日: ' + japan_date(row['uploadDate']))
            output.append('記事公開日: ' + published_of(row))
            if row.get('recordedOn'):
                output.append(('2日目の記録: ' if row['slug'] == 'manila3-01' else '撮影日: ') + row['recordedOn'])
            output += ['', '要約: ' + row['summary'], '']
            for fact in row.get('keyFacts') or []:
                output.append(f'- {fact["label"]}: {fact["value"]}')
            if row.get('leadHtml'):
                output.append(readable_legacy(row['leadHtml']))
            else:
                output.extend(row.get('lead') or [])
            for sec in row['sections']:
                output += ['', '### ' + sec['title'], '']
                output.extend(sec.get('paragraphs') or [readable_legacy(sec['legacyHtml'])])
            output += row.get('closing') or []
            output += ['', '---', '']
    text = '\n'.join(line.strip() for line in '\n\n'.join(output).splitlines())
    write_text(ROOT / 'llms-full.txt', re.sub(r'\n{3,}', '\n\n', text).rstrip() + '\n')


def load_rows():
    rows = read_json(DATA)['articles']
    if EARLY.exists():
        rows += read_json(EARLY)['articles']
    return rows


def main():
    global PUBLISHED
    p = argparse.ArgumentParser()
    p.add_argument('--refresh', action='store_true')
    p.add_argument('--strict', action='store_true')
    p.add_argument('--date', help='Actual first-publication date for this batch, YYYY-MM-DD')
    args = p.parse_args()
    if args.date:
        datetime.fromisoformat(args.date)
        PUBLISHED = args.date
    if args.refresh:
        refresh()
    rows = load_rows()
    if args.strict:
        assert {row['series'] for row in rows} == SERIES.keys(), 'Series inventory differs from the publishing configuration'
        assert len({row['slug'] for row in rows}) == len(rows), 'Duplicate article slugs'
        untitled = [r['slug'] for r in rows if not TITLES.get(r['slug'], {}).get('en')]
        assert not untitled, 'Add a Japanese and English title and a day/night mood to docs/article-titles.json: ' + ', '.join(untitled)
        incomplete = [r['slug'] for r in rows if r['series'] not in NO_HUB and (r['imageStatus'] != 'complete' or not r['images'])]
        assert not incomplete, 'Incomplete images: ' + ', '.join(incomplete)
        for row in rows:
            for im in row['images']:
                assert (ROOT / im['output']).exists(), im['output']
                assert (ROOT / im['output'].replace('.webp', '-720.webp')).exists(), im['output']
    for row in rows:
        article(row, rows)
    for series in SERIES:
        group = series_rows(rows, series)
        if group and series not in NO_HUB:
            series_hub(series, group, rows)
    blog_index(rows)
    full_text(rows)
    for row in rows:
        T.pairs[plain(title_of(row))] = TITLES[row['slug']]['en']
    save_words(T.pairs)
    for series in SERIES:
        if series not in NO_HUB and series != 'hochiminh':
            save_words({}, f'blog/series-{series}', merge=True)
    print(f'Rendered {len(rows)} stories, {len(set(r["series"] for r in rows) - NO_HUB)} series hubs, blog index and llms-full.txt.')


if __name__ == '__main__':
    main()
