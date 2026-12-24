"""Build the pages that are not travel stories.

Generated in full: destination guides, answer pages, profile, enquiry page, video directory and
watch pages, privacy policy, 404, and the static English versions.
Written by hand, with only marked parts filled in here: index.html and ktv/*.html.
Run after build_travel_articles.py and before build_seo.py.
"""
from __future__ import annotations

from datetime import date
from functools import lru_cache
import json
import re

from PIL import Image

from audit_seo import ORIGIN, ROOT
from build_travel_articles import (NO_HUB, SERIES, SERIES_EN, TITLES, card, duration_clock, hero, hub_url, japan_date, load_rows,
                                   route, seconds_of, series_order, series_rows, title_of, trip_time)
from guide_content import CITY, GUIDES
from ktv_content import DETAIL, SHOPS
from prep_content import BEFORE, BOOKING, ENTRY, GEAR, PACK
from site_files import write_text
import site_shell
from site_shell import CHANNEL, CITIES, UPDATED, VERSION, Words, X_ACCOUNT, esc, plain, save_words, title_html
from translate_html import english

ROWS = load_rows()
BY_SLUG = {r['slug']: r for r in ROWS}
METADATA = json.loads((ROOT / 'scripts/video_metadata.json').read_text(encoding='utf-8'))
BUSINESS = json.loads((ROOT / 'docs/ktv-business-data.json').read_text(encoding='utf-8'))
HERO = '/' + json.loads((ROOT / 'assets/design-assets.json').read_text(encoding='utf-8'))['directory'] + '/hero-night.webp'
GUIDE = {g['slug']: g for g in GUIDES}
CITY_NAME = {k: (ja, en) for k, ja, en in CITIES}
# Pages that also exist as static English pages.
ENGLISH = {'/ktv/indexktv': '/en/ktv/', '/ktv/charm': '/en/ktv/charm', '/ktv/lex': '/en/ktv/lex', '/ktv/newkaimoana': '/en/ktv/newkaimoana',
           **{'/guide/' + g['slug']: '/en/guide/' + g['slug'] for g in GUIDES if g.get('english')}}
CARD_SIZES = '(min-width:1100px) 360px, (min-width:650px) 46vw, 92vw'


HEAD_SIZES = '(min-width:1000px) 62vw, 100vw'
# The word set in gold in each guide's heading.
GOLD = {'manila-airport-to-malate': ('マラテ', 'Malate'), 'malate-safety': ('治安', 'safe'), 'malate-ktv-price': ('料金', 'prices'), 'cebu-jtv-price': ('料金', 'prices'),
        'philippines-election-liquor-ban': ('禁酒令', 'liquor ban'), 'pattaya-koh-larn': ('ラン島', 'Koh Larn'), 'ho-chi-minh-nightlife': ('夜の街', 'at night'), 'solo-travel-costs': ('実費', 'really cost')}


# ---- small pieces -----------------------------------------------------------

@lru_cache(maxsize=None)
def geometry(path):
    with Image.open(ROOT / path.lstrip('/')) as im:
        return im.size


def pic(path, alt='', *, sizes=CARD_SIZES, eager=False, editorial=False, cls=''):
    """alt is already language-specific text."""
    path = '/' + path.lstrip('/')
    w, h = geometry(path)
    small = path.removesuffix('.webp') + '-720.webp'
    srcset = f' srcset="{small} 720w, {path} {w}w" sizes="{sizes}"' if w > 720 and (ROOT / small.lstrip('/')).exists() else ''
    return (f'<img {"data-editorial-image " if editorial else ""}{f"class={chr(34)}{cls}{chr(34)} " if cls else ""}src="{path}"{srcset} width="{w}" height="{h}" alt="{alt}" '
            f'{"fetchpriority=" + chr(34) + "high" + chr(34) if eager else "loading=" + chr(34) + "lazy" + chr(34)} decoding="async">')


def say(t, value):
    return t(*value) if isinstance(value, tuple) else value


def crumbs(t, *items):
    parts = [f'<a href="/">{t("ホーム", "Home")}</a>']
    for path, ja, en in items:
        parts.append(f'<a href="{path}">{t(ja, en)}</a>' if path else f'<span>{t(ja, en)}</span>')
    return f'<nav class="travel-breadcrumb" aria-label="{t.attr("パンくず", "Breadcrumb")}">{"<span>/</span>".join(parts)}</nav>'


def table(t, headers, rows, cls=''):
    """Rows become labelled blocks on phones, so nothing has to be scrolled sideways."""
    head = ''.join(f'<th scope="col">{t(*h)}</th>' for h in headers)
    body = ''
    for row in rows:
        cells = ''
        for i, cell in enumerate(row):
            tag = 'th scope="row"' if i == 0 else 'td'
            cells += f'<{tag}><span class="cell-label" aria-hidden="true">{t(*headers[i])}</span><div>{say(t, cell)}</div></{tag.split()[0]}>'
        body += f'<tr>{cells}</tr>'
    return f'<div class="data-table {cls}"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def rows_list(t, items, cls='link-rows'):
    """items: (href, title, short answer or '')"""
    out = ''
    for href, title, note in items:
        out += f'<li><a href="{href}"><b>{title}</b>{f"<span>{note}</span>" if note else "<span></span>"}<i aria-hidden="true">→</i></a></li>'
    return f'<ul class="{cls}">{out}</ul>'


def heading(t, title, more=None):
    link = f'<a href="{more[0]}">{t(*more[1])}</a>' if more else ''
    return f'<div class="section-head"><h2{f" id={chr(34)}{title[2]}{chr(34)}" if len(title) > 2 else ""}>{t(title[0], title[1])}</h2>{link}</div>'


def opening(t, trail, title, inner='', *, photo='', script='', cls=''):
    """The top of a page: heading on the left, photo fading in from the right, a handwritten line on it."""
    note = f'<p class="cine-script">{script}</p>' if script else ''
    return (f'<header class="cine-head {"has-photo" if photo else ""} {cls}">{f"<div class={chr(34)}cine-photo{chr(34)}>{photo}</div>" if photo else ""}'
            f'<div class="travel-shell">{crumbs(t, *trail)}<h1>{title}</h1>{inner}</div>{note}</header>')


def page(*, body, **kw):
    """The black-and-gold frame. Everything below the opening hangs on the home page's golden line."""
    top, mark, rest = body.partition('</header>')
    if mark and 'story-section' in rest or 'class="band' in rest:
        rest = re.sub(r'<section class="(band|story-section)', r'<section class="\1 journey-stage', rest)
        parts = rest.split(' journey-stage')
        for i in range(1, len(parts)):
            parts[i], n = re.subn(r'(<h2\b[^>]*>)', r'\1<span class="journey-marker" aria-hidden="true"></span>', parts[i], count=1)
            assert n, 'A section of the golden line needs a heading: ' + parts[i][:80]
        rest = ' journey-stage'.join(parts)
        body = f'{top}{mark}\n<div class="cine-atlas" id="journey-atlas"><svg class="journey-route" aria-hidden="true"><path></path></svg>{rest}</div>'
        kw['head'] = kw.get('head', '') + f'<script src="/assets/home-journey.js?v={VERSION}" defer></script>'
    return site_shell.page(body=body, look='cinema', **kw)


def story_cards(rows):
    return '<div class="article-grid">' + ''.join(card(r, cls='teaser-card') for r in rows) + '</div>'


def author_box(t):
    return (f'<section class="author-card" aria-labelledby="author-title"><img src="/images/tomoicon-192.webp" width="72" height="72" alt="" loading="lazy" decoding="async"><div>'
            f'<h2 id="author-title">{t("書いた人：とも", "Written by Tomo")}</h2><p>{t("東南アジアを一人で旅して、動画と文章に残しています。料金は自分が払った金額、感想は訪れたときのものです。", "I travel Southeast Asia alone and record it on video and in writing. Prices are what I paid, and impressions are from the time of the visit.")}</p>'
            f'<p class="author-links"><a href="/about">{t("プロフィール", "Profile")}</a><a href="{CHANNEL}" target="_blank" rel="noopener noreferrer me">YouTube ↗</a><a href="{X_ACCOUNT}" target="_blank" rel="noopener noreferrer me">X ↗</a></p></div></section>')


def player(t, vid, poster, alt, eager=False):
    info = METADATA[vid]
    length = duration_clock(info['duration'])
    label = t('この店を動画で見る', 'Watch the video')
    return (f'<div class="video-box" id="article-video"><div class="video-ratio"><iframe src="https://www.youtube.com/embed/{vid}?rel=0" title="{esc(info["title"])}" width="1280" height="720" loading="lazy" '
            f'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>'
            f'<button class="video-poster" type="button" data-play-video hidden aria-label="{t.attr("動画を再生", "Play the video")}">{pic(poster, alt, sizes="(min-width:1100px) 760px, 94vw", eager=eager)}<span class="play-symbol" aria-hidden="true">▶</span>'
            f'<span class="poster-label"><span>{label}</span><span>{length}</span></span></button></div>'
            f'<div class="video-foot"><span>{t("とも旅ちゃんねる · 本編動画", "Tomo Travel Channel · full video")}</span><a href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener noreferrer" data-video-id="{vid}" data-video-platform="youtube">{t("YouTubeで見る ↗", "Watch on YouTube ↗")}</a></div></div>')


def contact_form(t, *, subject, message):
    def field(ident, kind, ja, en, hint):
        control = (f'<textarea id="{ident}" name="{ident}" rows="7" required placeholder="{t.attr(*hint)}"></textarea>' if kind == 'textarea' else
                   f'<input type="{kind}" id="{ident}" name="{ident}" required {"autocomplete=" + chr(34) + {"name": "name", "email": "email"}[ident] + chr(34) if ident in ("name", "email") else ""} placeholder="{t.attr(*hint)}">')
        return f'<p class="form-field"><label for="{ident}">{t(ja, en)}</label>{control}</p>'
    return (f'<form id="contactForm" name="contact" method="POST" action="/?success=true" data-netlify="true" netlify-honeypot="bot-field">'
            f'<input type="hidden" name="form-name" value="contact"><input type="hidden" name="to-email" value="tomotravel.pm@gmail.com">'
            f'<p hidden><label><span>{t("この欄は空のままにしてください", "Leave this empty")}</span><input name="bot-field"></label></p>'
            f'<div class="form-pair">{field("name", "text", "お名前", "Your name", ("山田 太郎", "Taro Yamada"))}{field("email", "email", "メールアドレス", "Email", ("name@example.com", "name@example.com"))}</div>'
            f'{field("subject", "text", "件名", "Subject", subject)}{field("message", "textarea", "お問い合わせ内容", "Message", message)}'
            f'<p class="form-note">{t("4つとも入力が必要です。", "All four fields are required.")}</p><button class="btn btn-main" type="submit">{t("送信する", "Send")}</button></form>')


def enquiry_paths(t, filming='/filming'):
    items = [(filming, ('店舗を動画で紹介してほしい', 'Feature my venue in a video'), [('/videos/charm', '紹介動画の例', 'Example video'), ('/ktv/indexktv', '紹介した店', 'Venues covered')]),
             ('/portfolio/ja/', ('Webサイトを作ってほしい', 'Build a website for me'), [('/portfolio/ja/works/', '制作実績', 'Past work'), ('/portfolio/ja/pricing/', '制作料金', 'Pricing')])]
    return '<div class="enquiry-paths">' + ''.join(
        f'<div><a class="enquiry-main" href="{h}"><b>{t(*name)}</b><i aria-hidden="true">→</i></a><p>{"".join(f"<a href={chr(34)}{a}{chr(34)}>{t(b, c)}</a>" for a, b, c in links)}</p></div>' for h, name, links in items) + '</div>'


def save(file, markup, t, lang='ja'):
    if lang == 'en':
        for ja, en in ENGLISH.items():
            markup = markup.replace(f'href="{ja}"', f'href="{en}"').replace(f'href="{ja}#', f'href="{en}#')
    write_text(ROOT / file, markup)
    if lang == 'ja':
        key = file.removesuffix('.html').lower()
        save_words(t.pairs, key)


def alternates(path):
    return {'ja': path, 'en': ENGLISH[path]} if path in ENGLISH else None


def split_title(t, title, gold=('', '')):
    """'Main｜detail' as a heading with a smaller second line; `gold` is the word set in gold."""
    def two(text, mark, word):
        main, _, sub = text.partition(mark)
        assert word in main, (word, main)
        main = main.replace(word, f'<span class="gold">{word}</span>', 1) if word else main
        return main + (f'<span class="h1-sub">{sub[:1].upper() + sub[1:]}</span>' if sub else '')
    return t(two(title[0], '｜', gold[0]), two(title[1], ': ', gold[1]))


# ---- home ----------------------------------------------------------------------

QUESTIONS = [
    ('manila-airport-to-malate', ('マニラ空港からマラテまで、いくら？', 'How much is it from Manila airport to Malate?'), ('Grabで290ペソ', '290 pesos by Grab')),
    ('malate-safety', ('マラテは夜も歩ける？', 'Can I walk around Malate at night?'), ('深夜は300mでもGrab', 'After midnight, Grab even for 300 m')),
    ('malate-ktv-price', ('マラテのKTVは、いくらかかる？', 'What does a KTV in Malate cost?'), ('セット500〜600ペソ＋28％', 'Set 500–600 pesos + 28%')),
    ('cebu-jtv-price', ('セブのJTVは？', 'And a JTV in Cebu?'), ('1時間400〜600ペソ', '400–600 pesos an hour')),
    ('philippines-election-liquor-ban', ('選挙の日はお酒を飲める？', 'Can I drink on election day?'), ('前日と当日は飲めない', 'No, nor the day before')),
    ('pattaya-koh-larn', ('バンコクからパタヤへは？', 'How do I get from Bangkok to Pattaya?'), ('バスで131バーツ、約2時間', '131 baht by bus, about 2 hours')),
    ('ho-chi-minh-nightlife', ('ホーチミンの夜は、どこへ行く？', 'Where to go at night in Ho Chi Minh City?'), ('3つのエリアを比較', 'Three areas compared')),
    ('solo-travel-costs', ('東南アジアの一人旅、何にいくら？', 'What does a solo trip really cost?'), ('航空券は往復29,400円から', 'Flights from 29,400 yen return')),
]


def archive_facts():
    trips = [s for s in series_order(ROWS) if s not in NO_HUB]
    return len(ROWS), round(sum(seconds_of(r.get('duration')) for r in ROWS) / 3600), len({SERIES[s][1] for s in trips}), len(trips)


def city_cards(t):
    out = ''
    for key, ja, en in CITIES:
        c = CITY[key]
        count = sum(c['match'](r['slug']) for r in ROWS)
        out += (f'<a class="city-card" href="/guide/{key}"><span class="country-picture">{pic(c["image"], "", sizes="(min-width:1100px) 240px, (min-width:650px) 46vw, 92vw")}<span class="country-script" lang="en" translate="no">{en.removesuffix(" City")}</span></span>'
                f'<b><span>{t(ja, en)}</span><i aria-hidden="true">›</i></b><small>{t(f"旅行記{count}本", f"{count} stories")}</small></a>')
    return f'<div class="city-grid">{out}</div>'


# ---- guides ---------------------------------------------------------------------

EXTERNAL = ' target="_blank" rel="noopener noreferrer"'


def shop_table(t, shops=SHOPS):
    headers = [('店', 'Venue'), ('エリア', 'Area'), ('セット', 'Set'), ('指名', 'Request'), ('ドリンク', 'Ladies’ drink'), ('延長', 'Extension'), ('営業', 'Hours')]
    rows = []
    for s in shops:
        name = f'<a href="{s["page"]}"{EXTERNAL if s.get("external") else ""} lang="en">{s["name"]}{" ↗" if s.get("external") else ""}</a>'
        rows.append([name] + [s[k] for k in ('area', 'set', 'request', 'drink', 'extend', 'status')])
    return table(t, headers, rows, 'shop-table')


def block(t, b):
    kind = b[0]
    if kind == 'p':
        return f'<p>{t(b[1], b[2])}</p>'
    if kind == 'note':
        return f'<p class="guide-note">{t(b[1], b[2])}</p>'
    if kind == 'list':
        return '<ul class="plain-list">' + ''.join(f'<li>{t(*i)}</li>' for i in b[1]) + '</ul>'
    if kind == 'steps':
        return '<ol class="steps">' + ''.join(f'<li><div>{t(*i)}</div></li>' for i in b[1]) + '</ol>'
    if kind == 'table':
        return table(t, b[1], b[2])
    if kind == 'photo':
        return f'<figure class="story-photo">{pic(b[1], t.attr(*b[2]), sizes="(min-width:1100px) 720px, 94vw", editorial=True)}<figcaption>{t(*b[2])}</figcaption></figure>'
    if kind == 'shops':
        return shop_table(t, SHOPS[:5]) + f'<p class="fine">{t("単位はペソ。ドリンクは女性に頼む1杯です。税18％とサービス料10％は含みません。「–」は記録のない項目です。", "In pesos, before 18% tax and 10% service. A dash means I have no record.")}</p>'
    raise ValueError(kind)


def contents(t, items):
    links = ''.join(f'<li><a href="#{i}"><span>{n:02}</span><b>{f}</b></a></li>' for n, (i, f) in enumerate(items, 1))
    return links


def guide_page(g, lang='ja'):
    t = Words(lang)
    ja_path = '/guide/' + g['slug']
    path = ENGLISH[ja_path] if lang == 'en' else ja_path
    answers = ''.join(f'<li>{t(*a)}</li>' for a in g['answers'])
    city = g['city']
    trail = [('/guide/', '旅先ガイド', 'Guides')] + ([(f'/guide/{city}', *CITY_NAME[city])] if city else []) + [('', *g['short'])]
    toc, body = [], ''
    for n, (title, blocks) in enumerate(g['sections'], 1):
        toc.append((f's{n}', t(*title)))
        body += f'<section class="story-section" id="s{n}"><h2>{t(*title)}</h2>{"".join(block(t, b) for b in blocks)}</section>'
    if g.get('sources'):
        links = ''.join(f'<li><a href="{u}"{EXTERNAL}>{t(a + " ↗", b + " ↗")}</a></li>' for u, a, b in g['sources'])
        body += f'<section class="story-source"><h2>{t("確認した情報", "Sources")}</h2><ul class="plain-list">{links}</ul></section>'
    related = rows_list(t, [('/guide/' + s, t(*(GUIDE[s]['short'] if s in GUIDE else ('旅の準備', 'Before you go'))), '') for s in g['related']])
    contents_html = contents(t, toc)
    toc_title = t('このページの内容', 'On this page')
    label, value = g['asof']
    meta = f'<ul class="guide-meta"><li><span>{t(*label)}</span><b>{t(*value)}</b></li><li><span>{t("書いた人", "Written by")}</span><b><a href="/about">{t("とも", "Tomo")}</a></b></li></ul>'
    markup = f'''{opening(t, trail, split_title(t, g["title"], GOLD[g["slug"]]), meta, photo=pic(g["image"], "", sizes=HEAD_SIZES, eager=True))}
<div class="reading-grid travel-shell"><article class="story-prose guide-prose"><section class="answers" aria-labelledby="answers-title"><h2 id="answers-title">{t("先に答え", "The short answer")}</h2><ul>{answers}</ul></section><details class="mobile-contents"><summary>{toc_title}</summary><ol>{contents_html}</ol></details>{body}<section class="story-guides"><h2>{t("次に調べること", "Look up next")}</h2>{related}</section>{author_box(t)}</article><aside class="story-rail"><div class="rail-sticky"><nav class="desktop-contents" aria-label="{t.attr("このページの内容", "On this page")}"><h2>{toc_title}</h2><ol>{contents_html}</ol></nav></div></aside></div>
<section class="band travel-shell" aria-labelledby="stories-title">{heading(t, ("もとになった旅行記", "The stories behind this page", "stories-title"), ("/blog", ("すべての旅行記", "All stories")))}{english_cards(t, [BY_SLUG[s] for s in g["articles"]]) if lang == "en" else story_cards([BY_SLUG[s] for s in g["articles"]])}</section>'''
    file = path.lstrip('/') + '.html'
    save(file, page(path=path, title=t(*g['title']), description=g['description'][lang == 'en'], body=markup, mood=g['mood'], current=g.get('current', 'guide'), lang=lang,
                    image=g['image'], kind='guide', words=t, alternates=alternates(ja_path), modified=UPDATED, published='2026-12-22'), t, lang)


def english_cards(t, rows):
    """Story cards on static English pages; the stories themselves open in English through the language switch."""
    out = ''
    summaries = json.loads((ROOT / 'i18n/en/common.json').read_text(encoding='utf-8'))['text']
    for r in rows:
        text = summaries.get(plain(r['summary']), '')
        text = text if isinstance(text, str) else plain(text.get('h') or text.get('t') or '')
        when = trip_time(r)
        out += (f'<article class="teaser-card"><a class="post-image" href="{route(r["file"])}" tabindex="-1" aria-hidden="true">{pic(hero(r)["output"], "")}</a><div class="post-copy"><h3><a href="{route(r["file"])}">{esc(TITLES[r["slug"]]["en"])}</a></h3>'
                f'<p>{esc(text)}</p><p class="post-meta"><small>{when[1][1] if when else ""}</small></p></div></article>')
    return f'<div class="article-grid">{out}</div>'


def series_lists(t, rows):
    """Every story of a destination, grouped by trip."""
    out = ''
    for key in series_order(rows):
        group = series_rows(rows, key)
        when = trip_time(group[0])
        items = ''.join(f'<li><a href="{route(r["file"])}">{t(title_of(r), TITLES[r["slug"]]["en"])}</a></li>' for r in group)
        out += f'<div class="trip-list"><h3><a href="{hub_url(key)}">{t(SERIES[key][0], SERIES_EN[key])}</a></h3><p>{t(*when[1]) if when else ""}</p><ol>{items}</ol></div>'
    return f'<div class="trip-lists">{out}</div>'


def city_page(key):
    c, t = CITY[key], Words('ja')
    ja, en = CITY_NAME[key]
    rows = [r for r in ROWS if c['match'](r['slug'])]
    newest = sorted([r for r in rows if r.get('uploadDate') and hero(r)], key=lambda r: r['uploadDate'], reverse=True)[:3]
    prep = {'short': ('旅の準備と入国の手続き', 'Preparing, and entry forms')}
    day = rows_list(t, [('/guide/' + s, t(*GUIDE.get(s, prep)['short']), t(*SHORT[s])) for s in c['guides']], 'answer-rows')
    night = ''
    if c['night']:
        items = [('/guide/' + s, t(*GUIDE[s]['short']), t(*SHORT[s])) for s in c['night']]
        extra = ''
        if key == 'manila':
            items.insert(0, ('/ktv/indexktv', t('マラテKTV・JTVマップ', 'Malate KTV and JTV map'), t('6店の場所と料金', 'Six venues, with prices')))
            extra = shop_cards(t, [s for s in SHOPS if not s.get('external')])
        night = f'<section class="band theme-night night-band" aria-labelledby="night-title"><div class="travel-shell">{heading(t, (*c["night_title"], "night-title"))}<p class="band-lead">{t(*c["night_lead"])}</p>{rows_list(t, items, "answer-rows")}{extra}</div></section>'
    seconds = sum(seconds_of(r.get('duration')) for r in rows)
    anchor = key if key != 'pattaya' else 'thailand'
    lead = (f'<p class="guide-lead">{t(*c["lead"])}</p><ul class="guide-meta"><li><span>{t("旅行記", "Stories")}</span><b>{t(f"{len(rows)}本", str(len(rows)))}</b></li>'
            f'<li><span>{t("動画", "Video")}</span><b>{t(f"約{max(1, round(seconds / 3600))}時間", f"About {max(1, round(seconds / 3600))} hours" if seconds > 5400 else "About 1 hour")}</b></li></ul>')
    body = f'''{opening(t, [("/guide/", "旅先ガイド", "Guides"), ("", ja, en)], split_title(t, c["title"], (ja, en)), lead, photo=pic(c["image"], t.attr(*c["alt"]), sizes=HEAD_SIZES, eager=True), script=f'<span lang="en" translate="no">{en.removesuffix(" City")}</span>', cls="is-city")}
<section class="band travel-shell" aria-labelledby="first-title">{heading(t, ("行く前に調べること", "Look up before you go", "first-title"))}{day}</section>{night}
<section class="band travel-shell" aria-labelledby="latest-title">{heading(t, (f"{ja}の新しい旅行記", f"Latest stories from {en}", "latest-title"), (f"/videos/#{anchor}", ("動画で見る", "Watch the videos")))}{story_cards(newest)}</section>
<section class="band travel-shell" aria-labelledby="all-title">{heading(t, ("旅ごとに読む", "Read trip by trip", "all-title"))}{series_lists(t, rows)}</section>'''
    save(f'guide/{key}.html', page(path=f'/guide/{key}', title=t(*c['title']), description=c['description'][0], body=body, mood='day', current='guide', image=c['image'], kind='city', words=t, modified=UPDATED), t)


SHORT = {s: a for s, _, a in QUESTIONS}
SHORT['travel-prep'] = ('持ち物、予約、入国の申請', 'Gear, booking, entry forms')


def night_photo():
    """The night sky of the home page."""
    return f'<img src="{HERO}" width="1672" height="941" alt="" fetchpriority="high" decoding="async">'


def guide_index():
    t = Words('ja')
    lead = f'<p class="guide-lead">{t("自分で歩いて払った記録から、旅の前に知りたいことを街ごと、質問ごとにまとめました。", "What you want to know before a trip, by city and by question, from places I walked and prices I paid.")}</p>'
    groups = ''
    for mood, title in [('day', ('移動、治安、お金', 'Getting around, safety, money')), ('night', ('夜の街', 'Nights out'))]:
        items = [('/guide/' + g['slug'], t(*g['short']), t(*SHORT[g['slug']])) for g in GUIDES if g['mood'] == mood]
        if mood == 'day':
            items.append(('/guide/travel-prep', t('旅の準備', 'Before you go'), t(*SHORT['travel-prep'])))
        inner = f'{heading(t, (*title, mood + "-title"))}{rows_list(t, items, "answer-rows")}'
        groups += f'<section class="band {"theme-night night-band" if mood == "night" else "travel-shell"}" aria-labelledby="{mood}-title">{f"<div class={chr(34)}travel-shell{chr(34)}>{inner}</div>" if mood == "night" else inner}</section>'
    body = f'''{opening(t, [("", "旅先ガイド", "Guides")], t('<span class="gold">旅先</span>ガイド', "Guides"), lead, photo=night_photo(), script=t("旅で出会う、<br>もうひとつの世界。", "Another world,<br>met on the road."), cls="is-night")}
<section class="band is-first travel-shell" aria-labelledby="city-title">{heading(t, ("街から選ぶ", "Choose a city", "city-title"))}{city_cards(t)}</section>{groups}'''
    save('guide/index.html', page(path='/guide/', title=t('旅先ガイド｜マニラ・セブ・ホーチミン・ハノイ・パタヤの一人旅', 'Guides: solo travel in Manila, Cebu, Ho Chi Minh City, Hanoi and Pattaya'),
                                  description='マニラ、セブ、ホーチミン、ハノイ、パタヤの一人旅ガイド。空港からの移動、治安、旅の費用、KTV・JTVの料金を、実際に払った金額をもとにまとめています。',
                                  body=body, current='guide', image=CITY['manila']['image'], kind='guide-index', words=t, modified=UPDATED), t)


def pr_link(t, url, label, pixel=''):
    img = f'<img class="pr-pixel" src="{esc(pixel)}" width="1" height="1" alt="">' if pixel else ''
    return f'<a class="btn btn-line" href="{esc(url)}" target="_blank" rel="nofollow noopener noreferrer sponsored">{t(label[0] + " ↗", label[1] + " ↗")}</a>{img}'


def prep_page():
    t = Words('ja')
    gear = ''
    for g in GEAR:
        links = ''
        for url, ja, en, pixel in g['links']:
            if g.get('ahamo'):
                # The programme's own code is used unchanged: link, rel and tracking image.
                links += f'<span class="btn btn-line ahamo-ad"><span>[PR] ahamo</span> <a href="{esc(url)}" rel="nofollow">{t(ja, en)}</a><img class="pr-pixel" border="0" width="1" height="1" src="{esc(pixel)}" alt=""></span>'
            else:
                links += pr_link(t, url, (ja, en), pixel)
        more = f'<p><a href="{g["more"][0]}">{t(g["more"][1], g["more"][2])}</a></p>' if g.get('more') else ''
        gear += f'<li><p class="prep-kind"><b>{t(*g["name"])}</b>{"" if g.get("ahamo") else "<span class=tag-pr>PR</span>"}</p><h3 lang="en">{g["item"]}</h3><p>{t(*g["text"])}</p>{more}<p class="prep-links">{links}</p></li>'
    pack = ''.join(f'<div><dt>{t(*a)}</dt><dd>{t(*b)}</dd></div>' for a, b in PACK)
    booking = ''
    for b in BOOKING:
        name = t(b['name'], b['en']) if b.get('en') else b['name']
        button = pr_link(t, b['url'], ('サイトを開く', 'Open the site')) if b['pr'] else f'<a class="btn btn-line" href="{b["url"]}"{EXTERNAL}>{t("サイトを開く ↗", "Open the site ↗")}</a>'
        booking += f'<li><h3>{name}</h3>{"<span class=tag-pr>PR</span>" if b["pr"] else ""}<p>{t(*b["text"])}</p><p class="prep-links">{button}</p></li>'
    entry = table(t, [('行き先', 'Destination'), ('申請', 'Form'), ('いつから', 'When'), ('内容', 'Notes'), ('公式サイト', 'Official site')],
                  [[a, b, c, d, f'<a href="{u}"{EXTERNAL}>{n} ↗</a>'] for a, b, c, d, u, n in ENTRY])
    steps = '<ol class="steps">' + ''.join(f'<li><div>{t(*b)}</div></li>' for b in BEFORE) + '</ol>'
    toc = contents(t, [('preparation', t('出発前にすること', 'Before you leave')), ('entry', t('国ごとの入国手続き', 'Entry forms by country')), ('equipment', t('持っていく物', 'What I pack')), ('booking', t('予約に使うサイト', 'Sites I book with'))])
    lead = f'''<p class="guide-lead">{t("配車アプリの登録、入国の電子申請、持ち物、予約。毎回していることを順番に並べました。", "Ride apps, electronic entry forms, packing and booking: what I do every time, in order.")}</p><ul class="guide-meta"><li><span>{t("入国手続きを確認した日", "Entry rules checked")}</span><b>{t("2026年12月22日", "December 22, 2026")}</b></li><li><span>{t("書いた人", "Written by")}</span><b><a href="/about">{t("とも", "Tomo")}</a></b></li></ul>'''
    body = f'''{opening(t, [("/guide/", "旅先ガイド", "Guides"), ("", "旅の準備", "Before you go")], t('東南アジア一人旅の<span class="gold">準備</span>', '<span class="gold">Preparing</span> for a solo trip in Southeast Asia'), lead, photo=pic("images/travel/manila3-01/scene-01.webp", "", sizes=HEAD_SIZES, eager=True))}
<div class="reading-grid travel-shell"><article class="story-prose guide-prose"><p class="pr-disclosure"><span>PR</span><b>{t("このページには広告リンクが含まれます。", "This page contains advertising links.")}</b></p><details class="mobile-contents"><summary>{t("このページの内容", "On this page")}</summary><ol>{toc}</ol></details>
<section class="story-section" id="preparation"><h2>{t("出発前にすること", "Before you leave")}</h2>{steps}</section>
<section class="story-section" id="entry"><h2>{t("国ごとの入国手続き", "Entry forms by country")}</h2>{entry}<p class="guide-note">{t("手続きは変わることがあります。出発の前に、必ず公式サイトで確かめてください。どれも無料なので、料金を求めるサイトは公式ではありません。", "Rules change, so check the official site before you leave. All of these are free; a site that asks for money is not the official one.")}</p></section>
<section class="story-section" id="equipment"><h2>{t("持っていく物", "What I pack")}</h2><ul class="prep-cards">{gear}</ul><dl class="pack-list">{pack}</dl></section>
<section class="story-section" id="booking"><h2>{t("予約に使うサイト", "Sites I book with")}</h2><ul class="prep-cards is-booking">{booking}</ul><p class="fine">{t("PRのリンクから予約すると、旅の資金の一部になります。", "Booking through a PR link helps fund the trips.")}</p></section>{author_box(t)}</article><aside class="story-rail"><div class="rail-sticky"><nav class="desktop-contents" aria-label="{t.attr("このページの内容", "On this page")}"><h2>{t("このページの内容", "On this page")}</h2><ol>{toc}</ol></nav></div></aside></div>'''
    save('guide/travel-prep.html', page(path='/guide/travel-prep', title=t('東南アジア一人旅の準備｜入国の電子申請・持ち物・予約サイト', 'Preparing for a solo trip in Southeast Asia: entry forms, packing and booking'),
                                        description='タイのTDAC、フィリピンのeTravel、ベトナムの入国申告など国ごとの手続きと、配車アプリの登録、持ち物、予約サイトを、毎回の旅の順番でまとめました。',
                                        body=body, current='guide', image='images/travel/manila3-01/scene-01.webp', kind='guide', words=t, modified=UPDATED, published='2026-12-22'), t)


# ---- profile and enquiries ---------------------------------------------------------

def about_page():
    t = Words('ja')
    count, hours, countries, trips = archive_facts()
    rows = []
    for key in [s for s in series_order(ROWS) if s not in NO_HUB]:
        group = series_rows(ROWS, key)
        when = trip_time(group[0])
        note = when[1] if when[0][0] == '旅した時期' else (f'動画公開 {when[1][0]}', f'Video published {when[1][1]}')
        rows.append([(f'<a href="{hub_url(key)}">{SERIES[key][0]}</a>', f'<a href="{hub_url(key)}">{SERIES_EN[key]}</a>'), note, (f'{len(group)}本', str(len(group)))])
    history = table(t, [('旅', 'Trip'), ('時期', 'When'), ('旅行記', 'Stories')], rows)
    lead = f'''<p class="guide-lead">{t("30代で一人旅を始め、東南アジアを中心に動画と文章で記録しています。YouTubeとこのサイトの名前は「とも旅ちゃんねる」です。", "I started travelling alone in my thirties and record it on video and in writing, mostly in Southeast Asia, as “Tomo Travel Channel” on YouTube and here.")}</p><p class="author-links"><a href="{CHANNEL}" target="_blank" rel="noopener noreferrer me">YouTube ↗</a><a href="{X_ACCOUNT}" target="_blank" rel="noopener noreferrer me">X ↗</a></p>'''
    # The same cut-out as on the home page: the filter drops the blue backdrop of the icon.
    portrait = ('<svg width="0" height="0" aria-hidden="true"><defs><filter id="portrait-chroma" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  8 0 -8 0 2" result="keyed"/><feComposite in="SourceGraphic" in2="keyed" operator="in"/></filter></defs></svg>'
                f'<img class="author-cutout" src="/images/tomoicon.png" alt="{t.attr("とも旅ちゃんねるのとも", "Tomo of Tomo Travel Channel")}" width="500" height="500" fetchpriority="high" decoding="async">')
    body = f'''{opening(t, [("", "プロフィール", "Profile")], t('<span class="gold">とも</span>', '<span class="gold">Tomo</span>'), lead, photo=portrait, script=t("見たことのない景色に<br>会いに行こう。", "Off to see places<br>I’ve never seen."), cls="is-profile")}
<div class="travel-shell profile-body story-prose guide-prose">
<dl class="figures"><div><dt>{t("旅行記", "Stories")}</dt><dd>{t(f"{count}本", str(count))}</dd></div><div><dt>{t("動画", "Video")}</dt><dd>{t(f"約{hours}時間", f"About {hours} hours")}</dd></div><div><dt>{t("旅した国", "Countries")}</dt><dd>{t(f"{countries}か国", str(countries))}</dd></div></dl>
<section class="story-section"><h2>{t("どんな旅をしているか", "How I travel")}</h2><p>{t("荷物は少なめ、予定はゆるめ。LCCと手頃なホテルを使い、昼は街を歩き、夜は店を訪ねます。英語は得意ではないので、単語と身振り、翻訳アプリで話します。", "Light luggage and loose plans. I fly low-cost, stay in affordable hotels, walk by day and visit bars at night. My English is limited, so I use single words, gestures and a translation app.")}</p><p>{t("お釣りが足りなかった日も、飲みすぎた夜も書いています。同じことが起きたときに、知っていれば困らないからです。", "I also write about the day my change was short and the night I drank too much, because knowing helps when it happens to you.")}</p></section>
<section class="story-section"><h2>{t("記事の作り方", "How the stories are made")}</h2><ul class="plain-list"><li>{t("自分で撮った動画と体験をもとに書いています。記事には、動画の該当する場面へのリンクを付けています。", "They are based on video I shot and things I did. Stories link to the matching moment in the video.")}</li><li>{t("料金は、払った金額か、その場で案内された金額です。いつの記録かも書いています。", "Prices are what I paid or was quoted on the spot, with the date of the record.")}</li><li>{t("写真は動画から切り出しています。一部は、字幕や国旗をAIの画像補修で消しています。", "Photos are frames from the video. In some, captions or flags have been removed with AI retouching.")}</li><li>{t("英語版は翻訳です。日本語の記事がもとになっています。", "The English version is a translation; the Japanese text is the original.")}</li></ul></section>
<section class="story-section"><h2>{t("広告について", "Advertising")}</h2><p>{t("ブログの記事には、Googleの広告を表示しています。予約サイトや機材の広告リンクには「PR」と付けています。", "Blog articles carry Google ads. Advertising links to booking sites and gear are marked “PR”.")}</p><p>{t("くわしくは<a href=\"/privacy-policy\">プライバシーポリシー</a>をご覧ください。", "See the <a href=\"/privacy-policy\">privacy policy</a> for details.")}</p></section>
<section class="story-section"><h2>{t("これまでの旅", "Trips so far")}</h2>{history}</section>
<section class="story-section"><h2>{t("仕事の依頼", "Work with me")}</h2><p>{t("店舗の動画取材と、Webサイトの制作を受けています。", "I film venues and build websites.")}</p>{enquiry_paths(t)}</section></div>'''
    save('about.html', page(path='/about', title=t('とも（とも旅ちゃんねる）のプロフィール', 'About Tomo, who runs Tomo Travel Channel'), description=f'とも旅ちゃんねるを運営する、ともの紹介。タイ、ベトナム、フィリピン、日本の一人旅を{count}本の旅行記と約{hours}時間の動画に記録しています。記事の作り方と広告の扱いもまとめています。',
                            body=body, image='/images/tomoicon.png', kind='about', words=t, modified=UPDATED), t)


def filming_page():
    t = Words('ja')
    points = [(('旅の流れの中で紹介します', 'Shown as part of a trip'), ('初めて訪れる人の目線で、入口から会計までを追います。料金や雰囲気も、見た人が選べるように伝えます。', 'I follow a first visit from the door to the bill, and cover prices and atmosphere so viewers can decide.')),
              (('撮影の範囲は先に決めます', 'What to film is agreed first'), ('写してよい場所と人、紹介する内容、日程を、撮影の前に相談します。お客さんの顔は写しません。', 'We agree on places, people, content and dates before filming. Other guests’ faces are not shown.')),
              (('動画と記事の両方に残ります', 'Both video and article'), ('YouTubeの動画に加えて、このサイトの記事や地図からも見つけてもらえます。', 'Besides the YouTube video, people can find you through an article and the map on this site.'))]
    cards_html = ''.join(f'<li><h3>{t(*a)}</h3><p>{t(*b)}</p></li>' for a, b in points)
    examples = [('/videos/charm', 'uf67dP5Cg70', 'ktv/photos/charm-stage.webp', 'Charm Music Lounge'), ('/blog/manila2-03', '5mqi8FUpd6g', 'ktv/photos/lex-lounge.webp', 'LEX Music Lounge'), ('/videos/new-kai-moana', 'T4Azkowjg14', 'ktv/photos/newkai-floor.webp', 'New Kai Moana')]
    video = ''.join(f'<li><a href="{h}">{pic(p, "")}<b lang="en">{n}</b><span>{duration_clock(METADATA[v]["duration"])}</span></a></li>' for h, v, p, n in examples)
    lead = f'''<p class="guide-lead">{t("KTV、JTV、バー、飲食店が対象です。日本から初めて訪れる人に、店の雰囲気と過ごし方を伝えます。", "KTVs, JTVs, bars and restaurants. I show first-time visitors from Japan what a place is like and how to enjoy it.")}</p><p class="hero-links"><a class="btn btn-main" href="#filming-inquiry">{t("取材を相談する", "Ask about coverage")}</a></p>'''
    body = f'''{opening(t, [("", "店舗の動画取材", "Video coverage for venues")], t('マニラのお店を、<br><span class="gold">旅動画</span>で紹介します', 'I film venues in Manila<br>for <span class="gold">travel videos</span>'), lead, photo=pic("ktv/photos/charm-stage.webp", "", sizes=HEAD_SIZES, eager=True), script=t("マニラの夜は、<br>まだ終わらない。", "The Manila night<br>isn’t over yet."))}
<section class="band is-first travel-shell" aria-labelledby="points-title">{heading(t, ("取材の進め方", "How it works", "points-title"))}<ul class="point-cards">{cards_html}</ul></section>
<section class="band theme-night night-band" aria-labelledby="examples-title"><div class="travel-shell">{heading(t, ("これまでの取材", "Venues covered so far", "examples-title"), ("/ktv/indexktv", ("KTVマップで見る", "See them on the map")))}<ul class="example-videos">{video}</ul></div></section>
<section class="band contact-band" id="contact" aria-labelledby="filming-inquiry"><div class="travel-shell contact-grid"><div><h2 id="filming-inquiry" tabindex="-1">{t("取材のご相談", "Ask about coverage")}</h2><p>{t("店名、場所、希望の時期、撮影できる内容をお書きください。マニラにいる日程に合わせて、個別に決めます。", "Please include the venue’s name, location, preferred dates and what can be filmed. We will fit it to my next stay in Manila.")}</p></div>{contact_form(t, subject=("店舗取材のご相談", "Coverage for my venue"), message=("店名、場所、希望の時期、業種など", "Name, location, preferred dates, type of venue"))}</div></section>'''
    save('filming.html', page(path='/filming', title=t('店舗の動画取材のご相談｜マニラのKTV・バー・飲食店', 'Video coverage for venues in Manila: KTVs, bars and restaurants'), description='マニラのKTV、JTV、バー、飲食店を旅動画で紹介します。取材の進め方と、これまでに撮影した店の動画、ご相談のフォームをまとめています。',
                              body=body, current='contact', image='ktv/photos/charm-stage.webp', kind='page', words=t, modified=UPDATED), t)


# ---- KTV map and shops -----------------------------------------------------------------

def shop_cards(t, shops=SHOPS):
    out = ''
    for s in shops:
        ext = EXTERNAL if s.get('external') else ''
        image = pic(f'ktv/photos/{s["photo"]}.webp', t.attr(*s['alt'])) if s['photo'] else f'<img src="https://i.ytimg.com/vi/{s["video"]}/hqdefault.jpg" width="480" height="360" alt="{t.attr(*s["alt"])}" loading="lazy" decoding="async">'
        flag = f'<span class="flag">{t("休業中", "Closed")}</span>' if s.get('closed') else ''
        out += (f'<li class="shop-card"><a href="{s["page"]}"{ext}><span class="shop-photo">{image}{flag}</span><b lang="en">{s["name"]}{" ↗" if ext else ""}</b><small>{say(t, s["area"])}</small></a><p>{t(*s["blurb"])}</p></li>')
    return f'<ul class="shop-cards">{out}</ul>'


# ---- videos -----------------------------------------------------------------------------

WATCH = {
    'uf67dP5Cg70': ('charm', ('Charm Music Loungeの店内動画｜マニラ・マラテのKTV', 'Inside Charm Music Lounge: a KTV in Malate, Manila'),
                    ('マラテのホテルの3階にあるCharm Music Loungeを訪ねた動画です。ステージ、ソファ席、DAMのカラオケ、ショーの様子が見られます。', 'A visit to Charm Music Lounge, on the 3rd floor of a hotel in Malate: the stage, sofa seats, DAM karaoke and the show.'), '/ktv/charm'),
    'T4Azkowjg14': ('new-kai-moana', ('New Kai Moanaの店内動画｜マラテのJTV・休業前の記録', 'Inside New Kai Moana: a JTV in Malate, before it closed'),
                    ('マラテのNew Kai Moanaを訪ねた動画です。ランウェイのショーアップと、指名をしないローテーションの様子がわかります。改装で休業する前の記録です。', 'A visit to New Kai Moana in Malate, showing the runway show-up and the rotation system without a request. Filmed before it closed for renovation.'), '/ktv/newkaimoana'),
    'z5APVNRi0FQ': ('cebu-jtv', ('セブ島のJTVを訪ねた動画｜B-pinkとClub K', 'A night at JTVs in Cebu: B-pink and Club K'),
                    ('セブに着いた日の夜、B-pinkとClub Kを訪ねた動画です。店の雰囲気、会話、会計までの流れがわかります。', 'My first night in Cebu at B-pink and Club K: the mood, the conversation, and how the night ended up on the bill.'), '/guide/cebu-jtv-price'),
}
PLACES = [('ktv', ('マラテのKTV・JTV', 'KTVs and JTVs in Malate')), ('manila', ('マニラ', 'Manila')), ('cebu', ('セブ', 'Cebu')), ('ho-chi-minh', ('ホーチミン', 'Ho Chi Minh City')),
          ('hanoi', ('ハノイ', 'Hanoi')), ('thailand', ('バンコクとパタヤ', 'Bangkok and Pattaya')), ('japan', ('日本', 'Japan'))]


def catalog():
    shops = {d['video'] for d in DETAIL.values()}
    out = []
    for r in ROWS:
        vid = r.get('youtubeId')
        if not vid:
            continue
        place = 'ktv' if vid in shops else next(({'pattaya': 'thailand'}.get(k, k) for k, v in CITY.items() if v['match'](r['slug'])), 'japan')
        target = '/videos/' + WATCH[vid][0] if vid in WATCH else ('/ktv/lex' if vid == DETAIL['lex']['video'] else route(r['file'])) + '#article-video'
        out.append({'id': vid, 'row': r, 'place': place, 'target': target, **METADATA[vid]})
    return sorted(out, key=lambda v: v['uploadDate'], reverse=True)


def video_card(t, v, platform='site'):
    row = v['row']
    note = f'<small class="flag">{t("休業前の映像", "Before closure")}</small>' if v['id'] == 'T4Azkowjg14' else ''
    day = japan_date(v['uploadDate'])
    return (f'<article class="video-card"><a href="{v["target"]}" data-video-id="{v["id"]}" data-video-platform="{platform}"><span class="video-thumb"><img src="https://i.ytimg.com/vi/{v["id"]}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async">'
            f'<span class="video-length">{duration_clock(v["duration"])}</span>{note}</span><h3>{t(title_html(title_of(row)), TITLES[row["slug"]]["en"])}</h3><time datetime="{day}">{day.replace("-", ".")}</time></a></article>')


def video_pages():
    t, videos = Words('ja'), catalog()
    hours = round(sum(seconds_of(v['duration']) for v in videos) / 3600)
    nav, sections = '', ''
    for key, name in PLACES:
        group = [v for v in videos if v['place'] == key]
        nav += f'<li><a href="#{key}">{t(*name)}</a></li>'
        inner = f'{heading(t, (*name, key + "-title"), ("/ktv/indexktv", ("KTVマップで見る", "See the KTV map")) if key == "ktv" else (("/guide/" + {"thailand": "pattaya"}.get(key, key), ("街のガイドを読む", "Read the city guide")) if key != "japan" else None))}<div class="video-grid">{"".join(video_card(t, v) for v in group)}</div>'
        sections += f'<section class="band {"theme-night night-band" if key == "ktv" else "travel-shell"}" id="{key}" aria-labelledby="{key}-title">{f"<div class={chr(34)}travel-shell{chr(34)}>{inner}</div>" if key == "ktv" else inner}</section>'
    lead = f'''<p class="guide-lead">{t(f"{len(videos)}本、約{hours}時間。気になる街を選ぶと、動画と一緒に料金や行き方も読めます。", f"{len(videos)} videos, about {hours} hours. Pick a place to watch, then read the prices and directions.")}</p><ul class="jump-links">{nav}<li><a href="{CHANNEL}/videos"{EXTERNAL}>{t("YouTubeの新着 ↗", "Newest on YouTube ↗")}</a></li></ul>'''
    picks = ['manila2-02', 'manila-cebu-07', 'hochiminh2-07', 'thailand-04', 'manila2-08', 'hanoi-hochiminh-01', 'manila3-02', 'manila-cebu-05', 'manila-cebu-01']
    frames = ''.join(pic(hero(BY_SLUG[k])['output'], '', sizes='(min-width:1000px) 20vw, 34vw', eager=True) for k in picks)
    body = f'''{opening(t, [("", "動画", "Videos")], t('旅の<span class="gold">動画</span>を、<br>場所から探す', 'Find a travel <span class="gold">video</span><br>by place'), lead, photo=frames, script=t("旅は、<br>まだ終わらない。", "The journey<br>isn’t over yet."), cls="is-frames")}{sections}'''
    ordered = [v for key, _ in PLACES for v in videos if v['place'] == key]
    schema = [{'@type': 'ItemList', '@id': ORIGIN + '/videos/#videos', 'name': '旅の動画一覧', 'numberOfItems': len(ordered),
               'itemListElement': [{'@type': 'ListItem', 'position': i, 'url': ORIGIN + v['target'], 'name': title_of(v['row'])} for i, v in enumerate(ordered, 1)]}]
    save('videos/index.html', page(path='/videos/', title=t('旅の動画一覧｜マニラ・セブ・ホーチミン・ハノイ・タイ・日本', 'Travel videos: Manila, Cebu, Ho Chi Minh City, Hanoi, Thailand and Japan'),
                                   description=f'とも旅ちゃんねるの動画{len(videos)}本を、マニラ、セブ、ホーチミン、ハノイ、バンコクとパタヤ、日本に分けて一覧にしました。マラテのKTV・JTVの店内動画もここから見られます。',
                                   body=body, current='videos', image='https://i.ytimg.com/vi/uf67dP5Cg70/hqdefault.jpg', kind='video-index', words=t, schema=schema, modified=UPDATED), t)
    by_id = {v['id']: v for v in videos}
    for vid, (slug, title, text, more) in WATCH.items():
        t, v = Words('ja'), by_id[vid]
        row = v['row']
        related = [o for o in videos if o['id'] != vid and (o['place'] == v['place'] or (v['place'] == 'cebu' and o['place'] == 'cebu'))]
        related = sorted(related, key=lambda o: 'night' not in o['row']['themes'])[:3] if v['place'] != 'ktv' else (related + [o for o in videos if o['place'] == 'manila' and 'night' in o['row']['themes']])[:3]
        notice = f'<p class="shop-notice" role="note">{t(*DETAIL["newkai"]["notice"])}</p>' if vid == 'T4Azkowjg14' else ''
        links = f'<a class="btn btn-main" href="{more}">{t("料金を見る", "See the prices")}</a><a class="btn btn-line" href="{route(row["file"])}">{t("この日の旅行記を読む", "Read the full story")}</a><a class="btn btn-line" href="https://www.youtube.com/watch?v={vid}"{EXTERNAL} data-video-id="{vid}" data-video-platform="youtube">{t("YouTubeで見る ↗", "Watch on YouTube ↗")}</a>'
        day = japan_date(v['uploadDate'])
        body = f'''<div class="travel-shell watch-page">{crumbs(t, ("/videos/", "動画", "Videos"), ("", title[0].split("｜")[0], title[1].split(":")[0]))}<div class="video-ratio"><iframe src="https://www.youtube.com/embed/{vid}?rel=0&amp;playsinline=1" title="{esc(v["title"])}" width="1120" height="630" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>
<h1>{split_title(t, title)}</h1><ul class="guide-meta"><li><span>{t("動画の公開", "Published")}</span><b><time datetime="{day}">{day.replace("-", ".")}</time></b></li><li><span>{t("動画の長さ", "Length")}</span><b>{duration_clock(v["duration"])}</b></li></ul>{notice}<p class="guide-lead">{t(*text)}</p><p class="hero-links">{links}</p></div>
<section class="band travel-shell" aria-labelledby="related-title">{heading(t, ("あわせて見たい動画", "More to watch", "related-title"), ("/videos/", ("動画の一覧", "All videos")))}<div class="video-grid">{"".join(video_card(t, o) for o in related)}</div></section>'''
        save(f'videos/{slug}.html', page(path=f'/videos/{slug}', title=t(*title), description=text[0], body=body, mood='night', current='videos', image=f'https://i.ytimg.com/vi/{vid}/hqdefault.jpg', kind='watch', words=t, modified=UPDATED,
                                         head='<link rel="preconnect" href="https://www.youtube.com"><link rel="preconnect" href="https://i.ytimg.com">'), t)


def not_found():
    t = Words('ja')
    links = rows_list(t, [('/guide/', t('旅先ガイド', 'Guides'), ''), ('/ktv/indexktv', t('マラテKTV・JTVマップ', 'Malate KTV and JTV map'), ''), ('/blog#articles', t('旅行記を探す', 'Search the stories'), ''), ('/videos/', t('動画の一覧', 'All videos'), '')])
    body = f'<div class="travel-shell not-found"><h1>{t("ページが見つかりません", "Page not found")}</h1><p class="guide-lead">{t("アドレスが変わったか、削除されたページです。下から探してみてください。", "The address may have changed, or the page was removed. Try one of these.")}</p>{links}</div>'
    markup = page(path='/404', title=t('ページが見つかりません', 'Page not found'), description='お探しのページは見つかりませんでした。', body=body, kind='page', words=t)
    markup = markup.replace('content="index,follow,max-image-preview:large"', 'content="noindex,follow"').replace('"name="description"', '"name="description"')
    save('404.html', markup, t)


def privacy():
    """The legal text lives in docs/pages/privacy-policy.html and is placed in the shared design unchanged."""
    t = Words('ja')
    text = (ROOT / 'docs/pages/privacy-policy.html').read_text(encoding='utf-8')
    body = f'<div class="travel-shell legal-page"><div class="guide-head">{crumbs(t, ("", "プライバシーポリシー", "Privacy policy"))}<h1>{t("プライバシーポリシー", "Privacy policy")}</h1></div><div class="story-prose guide-prose legal-text">{text}</div></div>'
    write_text(ROOT / 'privacy-policy.html', page(path='/privacy-policy', title=t('プライバシーポリシー', 'Privacy policy'), description='とも旅ちゃんねるのプライバシーポリシー。取得する情報と利用目的、Cookie、アクセス解析、広告の配信、お問い合わせ先について定めています。', body=body, kind='legal', words=t, modified=UPDATED))
    save_words(t.pairs, 'privacy-policy', merge=True)


# ---- hand-written pages -----------------------------------------------------------
# The home page and the Japanese KTV pages are written by hand (index.html, ktv/*.html).
# Only the marked parts are filled in here: <!-- name:start --> ... <!-- name:end -->.

NEON = {'charm': '#ffd45a', 'lex': '#b9d7ff', 'newkai': '#ff4fb8', 'kamigo': '#ff4fb8', 'kissme': '#a7ff8a', 'ksayuri': '#ffe3a1'}


def fill(text, name, markup):
    pattern = re.compile(rf'(<!-- {name}:start -->).*?(<!-- {name}:end -->)', re.S)
    if len(pattern.findall(text)) != 1:
        raise ValueError(f'The marker "{name}" must appear exactly once.')
    return pattern.sub(lambda m: m[1] + markup + m[2], text)


HOME_WORDS = [
    ('東南アジア一人旅の動画と実費｜マニラ・セブ・ホーチミン・パタヤ', 'Solo travel in Southeast Asia: videos and real costs from Manila, Cebu, Ho Chi Minh City and Pattaya'), ('旅の前に知りたいこと', 'What to know before you go'), ('旅先ガイドを見る ›', {'h': 'See all guides <span aria-hidden="true">›</span>'}),
    ('自分で歩いて、払って分かったことです。', 'Learned by walking there and paying for it myself.'), ('街から選ぶ', 'Choose a city'), ('Charm Music Loungeの店内紹介｜とも旅ちゃんねる', 'A look inside Charm Music Lounge | Tomo Travel Channel'),
    ('マニラ空港からマラテまで', 'Manila airport to Malate'), ('Grabで290ペソ', '290 pesos by Grab'), ('マラテのKTV', 'KTVs in Malate'), ('90分500〜600ペソ＋28％', '500–600 pesos for 90 min, plus 28%'),
    ('マラテの夜道', 'Malate after dark'), ('深夜は300mでもGrab', 'Grab even for 300 m'), ('セブのJTV', 'JTVs in Cebu'), ('1時間400〜600ペソ', '400–600 pesos an hour'),
    ('バンコクからパタヤ', 'Bangkok to Pattaya'), ('バスで131バーツ', '131 baht by bus'), ('一人旅の航空券', 'Flights for one'), ('往復29,400円から', 'From 29,400 yen return'),
    ('Trip.com: 世界中のホテル予約で使える有名なサイトです。ホテルとセットで航空券の割引なども多くとも旅でも愛用しています。 主にTrip.comやSkyscanner、グーグルフライトを見て比較して買うことが多いです！マジでおすすめ！',
     'Trip.com: A well-known site for booking hotels worldwide. There are lots of discounts on flights bundled with hotels, and I use it all the time. I usually compare Trip.com, Skyscanner and Google Flights before buying. Seriously recommended!'),
    ('※上のリンクからご予約いただくと、チャンネル運営の支援になります。旅の応援、ありがとうございます！', '*Booking through the links above supports the channel. Thanks for supporting my travels!'),
    ('GrabやBoltなどの配車アプリは事前にクレジットカードなど日本で登録しておかないとSMS認証などができなくて詰むことがあるので注意！現地でSIMを買ってからでは遅いケースがあります。',
     "If you don't register ride-hailing apps like Grab and Bolt with a credit card in Japan beforehand, SMS verification and the like may fail and leave you stuck! Sometimes it's too late once you've bought a local SIM."),
    ('各国入出国には電子申請が必要なケースが増えています。例えばフィリピンならeTravel、タイならTDAC、アメリカならESTAです。国ごとの手続きと公式サイトは旅の準備にまとめています。帰国時は「Visit Japan Web」に登録しておくと入国がスムーズです。',
     {'h': 'More and more countries require online forms for entry and exit: eTravel for the Philippines, TDAC for Thailand, ESTA for the US. The forms and official sites are listed in <a href="/guide/travel-prep#entry">Before you go</a>. Registering with “Visit Japan Web” makes re-entering Japan smoother.'}),
]


def refresh_home():
    t = Words('ja')
    latest = sorted([r for r in ROWS if r.get('uploadDate') and hero(r)], key=lambda r: r['uploadDate'], reverse=True)
    cards, links = '', ''
    for r in latest[:3]:
        name = title_html(t(title_of(r), TITLES[r['slug']]['en']))
        cards += (f'\n<div class="article-card"><a href="{route(r["file"])}">{pic(hero(r)["output"], "", sizes="(min-width:640px) 32vw, 92vw")}'
                  f'<div class="article-card-content"><h3>{name}</h3></div></a></div>')
    for r in latest[:5]:
        links += f'\n<li class="recommended-item"><a class="recommended-link" href="{route(r["file"])}"><i class="fas fa-star" aria-hidden="true"></i>{t(title_of(r), TITLES[r["slug"]]["en"])}</a></li>'
    file = ROOT / 'index.html'
    text = fill(fill(file.read_text(encoding='utf-8'), 'latest-stories', cards + '\n'), 'latest-links', links + '\n')
    write_text(file, text)
    save_words({**t.pairs, **dict(HOME_WORDS)}, 'index', merge=True)
    # Words of the shared header, used on every page that carries it.
    save_words({'旅先ガイドへ': 'Go to Guides', 'とも旅ちゃんねるVLOG': {'h': '<span class="brand-gold">Tomo Travel</span> Channel <span class="vlog-text">VLOG</span>', 't': 'Tomo Travel Channel VLOG'}, 'Android版をDL（v42.0.1） ↓': {'h': 'Download for Android (v42.0.1) <span aria-hidden="true">↓</span>'}})


def neon_prices(t):
    head = [('店', 'Venue'), ('セット', 'Set'), ('指名', 'Request'), ('ドリンク', 'Ladies’ drink'), ('延長', 'Extension'), ('営業', 'Hours')]

    def cell(name, value):
        label = f'<span class="cell-name" aria-hidden="true">{t(*name)}</span>'
        if value == '–':
            return f'<td class="is-none">{label}<b>–</b></td>'
        if isinstance(value, str):
            return f'<td>{label}<b>{value}</b></td>'
        (ja, number), en = value[0].rsplit(' ', 1), value[1].rsplit(' ', 1)[0]
        return f'<td>{label}<b>{number}</b><small>{t(ja, en)}</small></td>'
    rows = ''
    for s in SHOPS:
        rows += (f'<tr style="--neon:{NEON[s["key"]]}"><th scope="row"><a href="{s["page"]}"{EXTERNAL if s.get("external") else ""} lang="en">{s["name"]}{" ↗" if s.get("external") else ""}</a><span class="shop-place">{say(t, s["area"])}</span></th>'
                 + ''.join(cell(head[i], s[k]) for i, k in enumerate(('set', 'request', 'drink', 'extend'), 1))
                 + f'<td class="is-text{" is-closed" if s.get("closed") else ""}"><span class="cell-name" aria-hidden="true">{t(*head[5])}</span><b>{say(t, s["status"])}</b></td></tr>')
    return (f'\n    <section class="price-section" aria-labelledby="ktv-prices-heading"><h2 id="ktv-prices-heading">{t("6店の料金を比べる", "Compare prices at six venues")}</h2>'
            f'<p>{t("単位はペソです。会計のときに、税とサービス料の<strong>28％</strong>が加わります。", "Prices are in pesos. Tax and service add <strong>28%</strong> to the bill.")}</p>'
            f'<table class="neon-prices"><thead><tr>{"".join(f"<th scope={chr(34)}col{chr(34)}>{t(*h)}</th>" for h in head)}</tr></thead><tbody>{rows}</tbody></table>'
            f'<p class="price-note">{t("ドリンクは女性に頼む1杯の料金です。Charm、LEX、New Kai Moanaは店の料金表、K.AMIGOとKISS MEは2026年に訪れたときの説明をもとにしています。「–」は記録のない項目です。料金は変わることがあるため、行く前に店へご確認ください。", "The drink price is for one drink for a host. Charm, LEX and New Kai Moana are from the venues’ price lists; K.AMIGO and KISS ME are what I was told when I visited in 2026. A dash means I have no record. Prices can change, so please check with the venue before you go.")}</p></section>\n')


def refresh_games():
    """The game pages use the home page's header as it is; everything else on them is written by hand."""
    for name in ('games/index', 'games/beat-tripper/index', 'games/nightwalker-2/index'):
        file = ROOT / f'{name}.html'
        text = file.read_text(encoding='utf-8')
        header = site_shell.cinema_header('games').split('\n', 1)[1]
        text, n = re.subn(r'<header id="header">.*?</header>', lambda _: header, text, count=1, flags=re.S)
        assert n == 1
        write_text(file, text)


KTV_WORDS = [('ほかの店と料金を比べる', 'Compare prices with other venues'), ('訪ねた日の旅行記を読む', 'Read the story of my visit'), ('料金を比べる', 'Compare prices')]
def refresh_ktv():
    """Fill the marked parts of the Japanese KTV pages, then write their static English versions."""
    shared = (ROOT / 'docs/pages/ktv-header.html').read_text(encoding='utf-8')
    english_meta = {'indexktv': ('KTV and JTV map of Malate, Manila: prices at six venues compared',
                                 'Six KTVs (JTVs) in Malate, Manila compared on a map and in a price table: Charm, LEX, New Kai Moana, K.AMIGO, KISS ME and K SAYURI, with set prices, fees and videos from inside.'),
                    **{d['file'][4:-5]: (d['title'][1], d['description'][1]) for d in DETAIL.values()}}
    for name in english_meta:
        t = Words('ja')
        file = ROOT / f'ktv/{name}.html'
        text = fill(file.read_text(encoding='utf-8'), 'site-header', '\n' + shared)
        if name == 'indexktv':
            text = fill(text, 'ktv-prices', neon_prices(t))
        ja_title = re.search(r'<title>(.*?) \| ', text)[1]
        for ja, en in KTV_WORDS + [(ja_title, english_meta[name][0])]:
            t(ja, en)
        write_text(file, text)
        save_words(t.pairs, 'ktv/' + name, merge=True)
        write_ktv_english(name, text, *english_meta[name])


def write_ktv_english(name, text, title, description):
    """/en/ktv/... is the same page as /ktv/..., translated with the page's dictionary."""
    ja_path = '/ktv/' + name
    path = ENGLISH[ja_path]
    head, body = text.split('</head>', 1)
    missing = []
    body = english(body, 'ktv/' + name, missing)
    assert not missing, f'ktv/{name}: no English for {list(dict.fromkeys(missing))}'
    body = body.replace('<div data-lang-switch></div>', f'<div class="tt-lang" role="group" aria-label="Language"><a class="tt-lang__btn" href="{ja_path}?lang=ja" lang="ja" hreflang="ja">日本語</a><span class="tt-lang__btn" aria-current="true">English</span></div>')
    for ja, en in ENGLISH.items():
        body = re.sub(rf'href="(?:{ORIGIN})?{ja}(?=["#])', f'href="{en}', body)
    head = re.sub(r'<html\b[^>]*>', '<html lang="en">', head, count=1)
    head = re.sub(r'<title>.*?</title>', f'<title>{esc(title)} | {site_shell.SITE["en"]}</title>', head, count=1, flags=re.S)
    head = re.sub(r'(<meta name="description" content=")[^"]*"', lambda m: m[1] + esc(description) + '"', head, count=1)
    head = re.sub(r'\s*<meta\b[^>]*(?:property|name)="(?:og|twitter):(?!image")[^>]*>', '', head)
    head = re.sub(r'<link\b[^>]*rel="canonical"[^>]*>', f'<link rel="canonical" href="{ORIGIN + path}">', head, count=1)
    head = re.sub(r'<script\b[^>]*i18n\.js[^>]*></script>', "<script>try{localStorage.setItem('tt-lang','en')}catch(e){}</script>", head)
    if name == 'indexktv':
        nodes = [{'@type': 'ItemList', '@id': ORIGIN + path + '#shops', 'name': title, 'numberOfItems': len(SHOPS), 'itemListElement': [
            {'@type': 'ListItem', 'position': i, 'name': s['name'], 'url': s['page'] if s.get('external') else ORIGIN + ENGLISH[s['page']]} for i, s in enumerate(SHOPS, 1)]}]
    else:
        nodes = json.loads(json.dumps(BUSINESS[name]).replace(ORIGIN + ja_path + '#article', ORIGIN + path + '#article').replace(ORIGIN + ja_path + '#webpage', ORIGIN + path + '#webpage'))
        nodes = [{**{k: v for k, v in n.items() if k != 'dateModified'}, 'inLanguage': 'en', 'headline': title} if n.get('@type') == 'Article' else {k: v for k, v in n.items() if k not in ('description', 'priceRange')} for n in nodes]
    schema = f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": nodes}, ensure_ascii=False)}</script>'
    head = re.sub(r'\s*<script\b[^>]*application/ld\+json[^>]*>.*?</script>', '', head, flags=re.S) + schema + '\n'
    write_text(ROOT / (path.lstrip('/') + ('index.html' if path.endswith('/') else '.html')), head + '</head>' + body)


def main():
    date.fromisoformat(UPDATED)
    refresh_home()
    refresh_ktv()
    refresh_games()
    guide_index()
    prep_page()
    for g in GUIDES:
        guide_page(g)
        if g.get('english'):
            guide_page(g, 'en')
    for key in CITY:
        city_page(key)
    about_page()
    filming_page()
    video_pages()
    privacy()
    not_found()
    print(f'Refreshed home, {len(GUIDES) + 2 + len(CITY)} guide pages, profile, enquiry page, {1 + len(DETAIL)} KTV pages, {1 + len(WATCH)} video pages and {len(ENGLISH)} English pages.')


if __name__ == '__main__':
    main()
