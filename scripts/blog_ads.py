"""Render a responsive AdSense unit at the end of eligible blog articles."""
from html import unescape
import re
from unicodedata import normalize

from audit_seo import Document

# Existing articles reviewed for KTV, JTV, and related nightlife coverage.
BLOG_AD_EXCLUSIONS = frozenset({
    'blog/cebu1st2.html',
    'blog/cebu1st4.html',
    'blog/cebu1st5.html',
    'blog/cebu1st6.html',
    'blog/cebu2nd3.html',
    'blog/cebu2nd4.html',
    'blog/cebu2nd5.html',
    'blog/cebu2nd7.html',
    'blog/cebu2nd8.html',
    'blog/cebu3rd1.html',
    'blog/cebu3rd3.html',
    'blog/cebu3rd4.html',
    'blog/cebu3rd6.html',
    'blog/cebu4-02.html',
    'blog/cebu4-03.html',
    'blog/cebu4-04.html',
    'blog/cebu4-05.html',
    'blog/cebu4-06.html',
    'blog/cebu4-07.html',
    'blog/hanoi-hochiminh-02.html',
    'blog/hanoi-hochiminh-03.html',
    'blog/hanoi-hochiminh-04.html',
    'blog/hochiminh2-02.html',
    'blog/hochiminh2-03.html',
    'blog/hochiminh2-04.html',
    'blog/hochiminh2-05.html',
    'blog/hochiminh2-09.html',
    'blog/hochiminh2.html',
    'blog/hochiminh4.html',
    'blog/hochiminh5.html',
    'blog/manila-02.html',
    'blog/manila-04.html',
    'blog/manila-06.html',
    'blog/manila-cebu-02.html',
    'blog/manila-cebu-03.html',
    'blog/manila-cebu-07.html',
    'blog/manila-cebu-09.html',
    'blog/manila-cebu-10.html',
    'blog/manila2-03.html',
    'blog/manila2-05.html',
    'blog/manila2-06.html',
    'blog/manila2-08.html',
    'blog/manila2-09.html',
    'blog/thailand-03.html',
    'blog/thailand-05.html',
})

ARTICLE = re.compile(r'(<article\b[^>]*>)(.*?)</article>', re.S | re.I)
ARTICLE_CLASSES = {'story-prose', 'blog-content'}
HEADING = re.compile(r'<(title|h[1-3])\b[^>]*>(.*?)</\1>', re.S | re.I)
PARAGRAPH = re.compile(r'<p\b[^>]*>(.*?)</p>', re.S | re.I)
KTV_NAME = r'(?<![A-Z0-9])[KJ][. ・-]?T[. ・-]?V(?![A-Z0-9])'
KTV_TOPIC = re.compile(
    KTV_NAME + r'|キャバクラ|ガールズバー|ゴーゴーバー|カラオケ(?:ラウンジ|スナック|バー)|ショーアップ',
    re.I,
)
KTV_DETAIL = re.compile(
    KTV_NAME + r'(?:店)?(?:の(?:店内|料金|キャスト|システム)'
    r'|[へにをで]\s*(?:入店|入り|入った|行きました|行った|訪[ねれ問]|取材|再訪|はしご|飲[みん]))',
    re.I,
)
AD_STYLE = """
<style>
    .adsbygoogle.blog-end-ad[data-ad-status="filled"],
    .adsbygoogle.blog-end-ad[data-ad-status="unfill-optimized"] { margin-top: 2rem; }
    .adsbygoogle.blog-end-ad[data-ad-status="unfilled"] { display: none !important; }
</style>
"""
AD_UNIT = """
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1530966464868547" crossorigin="anonymous"></script>
<ins class="adsbygoogle blog-end-ad"
     style="display:block"
     data-ad-client="ca-pub-1530966464868547"
     data-ad-slot="6830790283"
     data-ad-format="horizontal"
     data-full-width-responsive="false"></ins>
<script>(window.adsbygoogle = window.adsbygoogle || []).push({});</script>
"""


def normalized_text(markup):
    return normalize('NFKC', unescape(re.sub(r'<[^>]+>', '', markup)))


def has_ktv_topic(head, body):
    headings = [heading for _, heading in HEADING.findall(head + body)]
    headings.extend(
        tag.get('content') or '' for tag in Document(head).select('meta')
        if (tag.get('name') or '').lower() == 'description'
    )
    return (any(KTV_TOPIC.search(normalized_text(value)) for value in headings)
            or any(KTV_DETAIL.search(normalized_text(value)) for value in PARAGRAPH.findall(body)))


def render_blog_ad(path):
    html = path.read_text(encoding='utf-8')
    articles = []
    for article in ARTICLE.finditer(html):
        attrs = Document(article[1]).select('article')[0]
        if ARTICLE_CLASSES.intersection((attrs.get('class') or '').split()):
            articles.append((article, attrs))
    if not articles:
        return None
    head_close = re.search(r'</head\s*>', html, re.I)
    if len(articles) != 1 or head_close is None or head_close.end() > articles[0][0].start():
        raise ValueError(f'{path.name}: expected one article after the document head')
    article, attrs = articles[0]
    head_end = head_close.start()
    if attrs.get('data-adsense') == 'off' or has_ktv_topic(html[:head_end], article[2]):
        return None
    if 'adsbygoogle' in html:
        raise ValueError(f'{path.name}: already contains an AdSense unit')

    article_end = article.end(2)
    return html[:head_end] + AD_STYLE + html[head_end:article_end] + AD_UNIT + html[article_end:]


def render_blog_ads(root):
    ads = {}
    for path in (root / 'blog').rglob('*.html'):
        relative = path.relative_to(root).as_posix()
        if relative == 'blog/index.html' or relative in BLOG_AD_EXCLUSIONS or path.is_symlink():
            continue
        html = render_blog_ad(path)
        if html is not None:
            ads[relative] = html
    return ads
