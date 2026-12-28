"""Page frames shared by the generated pages.

- look='cinema': guides, videos, profile, enquiries and the like. Black and gold, with the header
  of the home page (index.html is the original; the header is copied from there at build time).
- look='paper' : the blog. White paper by day (theme-day), black and gold for nights out (theme-night).
The home page, the KTV pages and the games are written by hand; the LP and the portfolio are separate.
"""
from __future__ import annotations

import html
import json
from pathlib import Path
import re

ORIGIN = 'https://tomotravel-pm.com'
SITE = {'ja': 'とも旅ちゃんねる', 'en': 'Tomo Travel Channel'}
# Date of the last site-wide change to titles, links and layout (sitemap lastmod).
UPDATED = '2026-12-22'
CHANNEL = 'https://www.youtube.com/@TomoTravel-PM'
X_ACCOUNT = 'https://x.com/tomotravel_pm'
VERSION = '20261223'
I18N_VERSION = '20261222'

# key, path, Japanese, English
NAV = [('guide', '/guide/', '旅先ガイド', 'Guides'), ('ktv', '/ktv/indexktv', 'KTVマップ', 'KTV map'),
       ('videos', '/videos/', '動画', 'Videos'), ('blog', '/blog', 'ブログ', 'Blog'),
       ('games', '/games/', 'ゲーム', 'Games'), ('contact', '/#contact', 'お問い合わせ', 'Contact')]
CITIES = [('manila', 'マニラ', 'Manila'), ('cebu', 'セブ', 'Cebu'), ('ho-chi-minh', 'ホーチミン', 'Ho Chi Minh City'),
          ('hanoi', 'ハノイ', 'Hanoi'), ('pattaya', 'パタヤ', 'Pattaya')]
FOOTER = [
    (('旅先', 'Destinations'), [(f'/guide/{k}', ja, en) for k, ja, en in CITIES]),
    (('調べる', 'Practical guides'), [
        ('/guide/manila-airport-to-malate', '空港からマラテへ', 'Airport to Malate'),
        ('/guide/malate-safety', 'マラテの治安', 'Safety in Malate'),
        ('/guide/solo-travel-costs', '一人旅の実費', 'What trips really cost'),
        ('/guide/travel-prep', '旅の準備', 'Before you go')]),
    (('夜の街', 'Night out'), [
        ('/ktv/indexktv', 'マラテKTVマップ', 'Malate KTV map'),
        ('/guide/malate-ktv-price', 'マラテのKTV料金', 'KTV prices in Malate'),
        ('/guide/cebu-jtv-price', 'セブのJTV料金', 'JTV prices in Cebu'),
        ('/guide/ho-chi-minh-nightlife', 'ホーチミンの夜', 'Ho Chi Minh City at night')]),
    (('このサイト', 'About'), [
        ('/about', 'プロフィール', 'Profile'), ('/filming', '店舗の動画取材', 'Video coverage for venues'),
        ('/portfolio/ja/', 'Webサイト制作', 'Web design'), ('/sitemap', 'サイトマップ', 'Site map'),
        ('/privacy-policy', 'プライバシーポリシー', 'Privacy policy')]),
]

GTAG = '''<script async src="https://www.googletagmanager.com/gtag/js?id=G-JKY9ZSJK82"></script>
<script>window.dataLayer = window.dataLayer || []; function gtag(){dataLayer.push(arguments);} gtag('js', new Date()); gtag('config', 'G-JKY9ZSJK82');</script>'''


def esc(value):
    return html.escape(str(value), quote=True)


def plain(markup):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', '', str(markup))).split())


def title_html(value):
    """A title for display: the dividing bar never starts a line."""
    return re.sub(r'(\S)｜', r'<span class="nb">\1｜</span>', esc(value))


class Words:
    """Picks a language and records Japanese -> English pairs for the language switch."""

    def __init__(self, lang='ja'):
        self.lang = lang
        self.pairs = {}

    def __call__(self, ja, en=None):
        """Text (inline HTML allowed) that fills one element on its own."""
        if en is None:
            return ja
        if self.lang == 'en':
            return en
        a, b = ja, en
        # "<a>text</a>" on its own: the switch translates the text inside the link.
        while (m := re.fullmatch(r'<(\w+)\b[^>]*>((?:(?!</\1>).)*)</\1>', a.strip(), re.S)) and (n := re.fullmatch(r'<(\w+)\b[^>]*>(.*)</\1>', b.strip(), re.S)):
            a, b = m[2], n[2]
        if re.search(r'[\u3040-\u30ff\u4e00-\u9fff]', plain(a)):
            self.pairs[plain(a)] = {'h': b} if re.search(r'<[a-z]|&\w+;', b) else b
        return ja

    def attr(self, ja, en):
        """Text for alt, title, aria-label and placeholder."""
        if self.lang == 'en':
            return esc(en)
        if re.search(r'[\u3040-\u30ff\u4e00-\u9fff]', ja):
            self.pairs[plain(ja)] = en
        return esc(ja)


def styles(pages=False):
    sheets = ['site-tokens.css', 'site-base.css'] + (['site-pages.css'] if pages else [])
    return ''.join(f'<link rel="stylesheet" href="/assets/{s}?v={VERSION}">' for s in sheets) + f'<script src="/assets/site.js?v={VERSION}" defer></script>'


FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700&amp;family=Noto+Serif+JP:wght@500;600;700&amp;family=Klee+One:wght@400;600&amp;display=swap">')


def cinema_styles():
    return FONTS + styles(True) + f'<link rel="stylesheet" href="/tokens.css?v={VERSION}"><link rel="stylesheet" href="/assets/site-cinema.css?v={VERSION}"><script src="/assets/home-cinematic.js?v={VERSION}" defer></script>'


def cinema_header(current='', lang='ja', alternate='/'):
    """The home page's own header, with its section links pointed back at the home page."""
    source = (Path(__file__).resolve().parents[1] / 'index.html').read_text(encoding='utf-8')
    text = re.search(r'<header id="header">.*?</header>', source, re.S)[0]
    text = re.sub(r'>\s+<', '><', text).replace('href="#destinations"', 'href="/videos/"').replace('href="#', 'href="/#').replace(ORIGIN + '/"', '/"').replace(f'href="{ORIGIN}/', 'href="/')
    target = {'guide': '/guide/', 'ktv': '/ktv/indexktv', 'videos': '/videos/', 'games': '/games/', 'contact': '/#contact'}.get(current)
    if target:
        text = text.replace(f'href="{target}"', f'href="{target}" aria-current="page"', 1)
    if lang == 'en':
        from translate_html import english
        missing = []
        text = english(text, 'index', missing)
        assert not missing, f'No English for the header: {missing}'
        text = text.replace('href="/ktv/indexktv"', 'href="/en/ktv/"').replace(
            '<div data-lang-switch></div>', f'<div class="tt-lang" role="group" aria-label="Language"><a class="tt-lang__btn" href="{alternate}?lang=ja" lang="ja" hreflang="ja">日本語</a><span class="tt-lang__btn" aria-current="true">English</span></div>')
        assert 'aria-current="true">English' in text
    return f'<a class="skip-link" href="#main-content">{"Skip to content" if lang == "en" else "本文へ移動"}</a>\n{text}'


def lang_switch(lang, alternate):
    if lang == 'en':
        return (f'<div class="header-lang"><div class="tt-lang tt-lang--inline" role="group" aria-label="Language"><a class="tt-lang__btn" href="{alternate}?lang=ja" lang="ja" hreflang="ja">日本語</a>'
                f'<span class="tt-lang__btn" aria-current="true">English</span></div></div>')
    return '<div class="header-lang" data-lang-switch></div>'


def header(current='', lang='ja', alternate='/', words=None, mood=''):
    t = words or Words(lang)
    links = []
    for key, path, ja, en in NAV:
        if lang == 'en' and key == 'ktv':
            path = '/en/ktv/'
        label = t(ja, en)
        on = ' aria-current="true"' if key == current else ''
        links.append(f'<a href="{path}" class="nav-{key}"{on}>{label}</a>')
    skip = t('本文へ移動', 'Skip to content')
    home, menu = t.attr('とも旅ちゃんねる ホーム', 'Tomo Travel Channel home'), t.attr('メインメニュー', 'Main menu')
    brand, tag = SITE[lang], t('ひとりで歩いた、旅の記録。', 'Notes from travelling solo')
    return (f'<a class="skip-link" href="#main-content">{skip}</a>\n'
            f'<header class="travel-header{" theme-" + mood if mood else ""}"><div class="travel-shell header-inner"><a class="travel-brand" href="/" aria-label="{home}"><img src="/images/tomoicon-96.webp" width="40" height="40" alt="">'
            f'<span class="brand-copy"><span class="brand-name">{t("とも旅ちゃんねる", "Tomo Travel Channel") if lang == "ja" else brand}</span><small>{tag}</small></span></a>'
            f'<nav aria-label="{menu}">{"".join(links)}</nav>{lang_switch(lang, alternate)}</div></header>')


def footer(lang='ja', words=None):
    t = words or Words(lang)
    columns = ''
    for (ja, en), links in FOOTER:
        rows = ''.join(f'<li><a href="{path}">{t(a, b)}</a></li>' for path, a, b in links)
        columns += f'<div><h2>{t(ja, en)}</h2><ul>{rows}</ul></div>'
    lead = t('楽しかったことも、うまくいかなかったことも。自分で歩いた旅を、動画と文章で。', 'The good parts and the parts that went wrong: trips I walked myself, on video and in writing.')
    return (f'<footer class="travel-footer"><div class="travel-shell"><div class="footer-top"><div class="footer-about"><a class="footer-brand" href="/">{t("とも旅ちゃんねる", "Tomo Travel Channel")}</a>'
            f'<p>{lead}</p><p class="footer-social"><a href="{CHANNEL}" target="_blank" rel="noopener noreferrer">YouTube ↗</a><a href="{X_ACCOUNT}" target="_blank" rel="noopener noreferrer">X ↗</a></p></div>'
            f'<nav class="footer-series" aria-label="{t.attr("フッターメニュー", "Footer menu")}">{columns}</nav></div>'
            f'<div class="footer-last"><span>{t("© 2026 とも旅ちゃんねる", "© 2026 Tomo Travel Channel")}</span><a href="#top">{t("ページの先頭へ ↑", "Back to top ↑")}</a></div></div></footer>')


def page(*, path, title, description, body, mood='day', current='', lang='ja', image='', kind='page', words=None,
         alternates=None, head='', body_class='', schema=None, published='', modified='', pages_css=True, header_mood='', wrap=True, look='paper'):
    """A complete document. build_seo.py adds canonical-derived metadata and JSON-LD afterwards."""
    t = words or Words(lang)
    alternates = alternates or {}
    links = ''.join(f'<link rel="alternate" hreflang="{k}" href="{ORIGIN + v}">' for k, v in alternates.items())
    if alternates:
        links += f'<link rel="alternate" hreflang="x-default" href="{ORIGIN + alternates["ja"]}">'
    graph = f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": schema}, ensure_ascii=False)}</script>' if schema else ''
    dates = (f'<meta property="article:published_time" content="{published}">' if published else '') + (f'<meta property="article:modified_time" content="{modified or published}">' if published else '')
    script = f'<script src="/assets/i18n.js?v={I18N_VERSION}"></script>' if lang == 'ja' else "<script>try{localStorage.setItem('tt-lang','en')}catch(e){}</script>"
    full = f'{title} | {SITE[lang]}'
    cinema = look == 'cinema'
    theme = '#0a0f0d' if cinema else '#080d0c' if mood == 'night' else '#faf9f5'
    top = cinema_header(current, lang, alternates.get('ja', '/')) if cinema else header(current, lang, alternates.get('ja', '/'), t, header_mood)
    return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
{GTAG}
<title>{esc(full)}</title>
<meta name="description" content="{esc(description)}"><meta name="robots" content="index,follow,max-image-preview:large">
<meta name="referrer" content="strict-origin-when-cross-origin"><meta name="theme-color" content="{theme}"><meta name="site-page-type" content="{kind}">
{dates}<meta property="og:image" content="{image if image.startswith('http') else ORIGIN + '/' + (image or '/images/tomoicon.png').lstrip('/')}">
<link rel="canonical" href="{ORIGIN + path}"><link rel="icon" href="/favicon.ico">{links}
{cinema_styles() if cinema else styles(pages_css)}{head}
{script}{graph}
</head><body id="top" class="travel-site {'cinema' if cinema else 'theme-' + mood} {body_class}" data-page-type="{kind}">{top}
{f'<main id="main-content" tabindex="-1">{body}</main>' if wrap else body}
{footer(lang, t)}</body></html>
'''


DICTIONARY = Path(__file__).resolve().parents[1] / 'i18n/en'


def save_words(pairs, page=None, merge=False):
    """Write English for the language switch: one file per page, or merged into common.json."""
    from site_files import write_text
    path = DICTIONARY / ('common.json' if page is None else f'pages/{page}.json')
    data = json.loads(path.read_text(encoding='utf-8')) if page is None or (merge and path.exists()) else {}
    data['text'] = {**data.get('text', {}), **pairs}
    path.parent.mkdir(parents=True, exist_ok=True)
    write_text(path, json.dumps(data, ensure_ascii=False, indent=2) + '\n')
