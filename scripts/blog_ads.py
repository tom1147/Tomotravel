"""Render one responsive AdSense unit at the end of each /blog article."""
import re

from audit_seo import Document

ARTICLE = re.compile(r'(<article\b[^>]*>)(.*?)</article>', re.S | re.I)
ARTICLE_CLASSES = {'story-prose', 'blog-content'}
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


def render_blog_ad(path):
    html = path.read_text(encoding='utf-8')
    articles = []
    for article in ARTICLE.finditer(html):
        attrs = Document(article[1]).select('article')[0]
        if ARTICLE_CLASSES.intersection((attrs.get('class') or '').split()):
            articles.append(article)
    if not articles:
        return None
    head_close = re.search(r'</head\s*>', html, re.I)
    if len(articles) != 1 or head_close is None or head_close.end() > articles[0].start():
        raise ValueError(f'{path.name}: expected one article after the document head')
    if 'adsbygoogle' in html:
        raise ValueError(f'{path.name}: already contains an AdSense unit')

    head_end = head_close.start()
    article_end = articles[0].end(2)
    return html[:head_end] + AD_STYLE + html[head_end:article_end] + AD_UNIT + html[article_end:]


def render_blog_ads(root):
    ads = {}
    for path in (root / 'blog').rglob('*.html'):
        relative = path.relative_to(root).as_posix()
        if relative == 'blog/index.html' or path.is_symlink():
            continue
        html = render_blog_ad(path)
        if html is not None:
            ads[relative] = html
    return ads
