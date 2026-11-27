"""Render a responsive AdSense unit at the end of eligible blog articles."""
import re

# Reviewed /blog articles. See docs/travel-publishing.md when adding an article.
BLOG_AD_ARTICLES = frozenset({
    'blog/cebu1st1.html',
    'blog/cebu1st3.html',
    'blog/cebu2nd6.html',
    'blog/cebu3rd2.html',
    'blog/cebu3rd5.html',
    'blog/cebu4-01.html',
    'blog/hanoi-hochiminh-01.html',
    'blog/hochiminh1.html',
    'blog/hochiminh2-01.html',
    'blog/hochiminh2-06.html',
    'blog/hochiminh2-07.html',
    'blog/hochiminh2-08.html',
    'blog/hochiminh3.html',
    'blog/hochiminh6.html',
    'blog/insta360x4.html',
    'blog/kanazawa-01.html',
    'blog/manila-01.html',
    'blog/manila-03.html',
    'blog/manila-05.html',
    'blog/manila-07.html',
    'blog/manila-cebu-01.html',
    'blog/manila-cebu-04.html',
    'blog/manila-cebu-05.html',
    'blog/manila-cebu-06.html',
    'blog/manila-cebu-08.html',
    'blog/manila-cebu-11.html',
    'blog/manila2-01.html',
    'blog/manila2-02.html',
    'blog/manila2-04.html',
    'blog/manila2-07.html',
    'blog/manila3-01.html',
    'blog/takanawa-01.html',
    'blog/thailand-01.html',
    'blog/thailand-02.html',
    'blog/thailand-04.html',
    'blog/thailand-06.html',
    'blog/thailand-07.html',
    'blog/thailand-08.html',
})

ARTICLE = re.compile(r'<article class="(?:story-prose|blog-content)"[^>]*>.*?</article>', re.DOTALL)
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
    articles = list(ARTICLE.finditer(html))
    if len(articles) != 1 or html.count('</head>') != 1 or 'adsbygoogle' in html:
        raise ValueError(f'{path.name}: expected one blog article with no existing AdSense unit')

    article_end = articles[0].end() - len('</article>')
    html = html[:article_end] + AD_UNIT + html[article_end:]
    return html.replace('</head>', AD_STYLE + '</head>', 1)
