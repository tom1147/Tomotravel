"""Freeze the 21 early articles (Cebu 1st-3rd and the Insta360 X4 guide) into the editorial dataset.

One-time migration, kept for reproducibility. It reads the published legacy HTML and keeps
every paragraph, heading, caption, table and PR link exactly as written. Old site chrome is
dropped: the second header, sidebar, dead tag links, share buttons, duplicated prev/next links
and the in-body YouTube channel button (the editorial template provides all of these).

Photos are copied to 1440px and 720px WebP under images/travel/<slug>/; originals are kept.
Output: docs/travel-legacy-early.json, read by build_travel_articles.py.

    python scripts/migrate_legacy_articles.py            # writes data and images
    python scripts/migrate_legacy_articles.py --check    # report only
"""
from __future__ import annotations

import argparse
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://tomotravel-pm.com'
OUT = ROOT / 'docs/travel-legacy-early.json'
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}
BLOCK = {'p', 'div', 'figure', 'figcaption', 'blockquote', 'ul', 'ol', 'li', 'table', 'thead', 'tbody', 'tr', 'td', 'th',
         'h2', 'h3', 'h4', 'section', 'nav', 'article', 'aside', 'dl', 'dt', 'dd'}

# slug, series, episode, source file
ARTICLES = [(f'cebu1st{i}', 'cebu1', i, f'blog/cebu1st{i}.html') for i in range(1, 7)]
ARTICLES += [('cebu2nd1', 'cebu2', 1, 'cebu2nd1.html'), ('cebu2nd2', 'cebu2', 2, 'cebu2nd2.html')]
ARTICLES += [(f'cebu2nd{i}', 'cebu2', i, f'blog/cebu2nd{i}.html') for i in range(3, 9)]
ARTICLES += [(f'cebu3rd{i}', 'cebu3', i, f'blog/cebu3rd{i}.html') for i in range(1, 7)]
ARTICLES += [('insta360x4', 'gear', 1, 'blog/insta360x4.html')]

# The published description of cebu2nd1 was the generic channel blurb; describe the article itself.
SUMMARY_OVERRIDES = {
    'cebu2nd1': '往復29,400円の直行便で、2泊4日のセブ島へ。シヌログ期間の空港でタクシーを1時間半待ち、東横インセブの客室をチェック。隣のJモールを歩き、ネオトーキョーのラーメンを食べてから、初日の夜へ向かいます。',
}
# The Insta360 page carried a placeholder date; Git history confirms first publication.
DATE_OVERRIDES = {'insta360x4': '2025-04-09'}
LOCATIONS = {'cebu1': 'フィリピン・セブ島', 'cebu2': 'フィリピン・セブ島', 'cebu3': 'フィリピン・セブ島', 'gear': '旅の撮影機材'}


class Node:
    def __init__(self, tag, attrs=(), parent=None):
        self.tag, self.attrs, self.children, self.parent = tag, dict(attrs), [], parent

    def classes(self):
        return (self.attrs.get('class') or '').split()

    def has(self, name):
        return name in self.classes()

    def find_all(self, pred):
        for child in self.children:
            if isinstance(child, Node):
                if pred(child):
                    yield child
                yield from child.find_all(pred)

    def text(self):
        return ''.join(c if isinstance(c, str) else c.text() for c in self.children if not isinstance(c, Comment))


class Comment(str):
    pass


class Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node('root')
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.cur)
        self.cur.children.append(node)
        if tag not in VOID:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        node = self.cur
        while node is not self.root and node.tag != tag:
            node = node.parent
        if node is not self.root:
            self.cur = node.parent

    def handle_data(self, data):
        self.cur.children.append(data)

    def handle_comment(self, data):
        self.cur.children.append(Comment(data))


def parse(markup):
    b = Builder()
    b.feed(markup)
    b.close()
    return b.root


def serialize(node):
    if isinstance(node, Comment):
        return ''
    if isinstance(node, str):
        return html.escape(re.sub(r'\s+', ' ', node), quote=False)
    attrs = ''.join(f' {k}' if v is None else f' {k}="{html.escape(v, quote=True)}"' for k, v in node.attrs.items())
    inner = ''.join(serialize(c) for c in node.children)
    if node.tag in BLOCK:
        inner = inner.strip()
    return f'<{node.tag}{attrs}>' if node.tag in VOID else f'<{node.tag}{attrs}>{inner}</{node.tag}>'


def el(tag, attrs=None, children=None):
    node = Node(tag, (attrs or {}).items())
    node.children = list(children or [])
    return node


def is_pixel(img):
    src = img.attrs.get('src') or ''
    return img.attrs.get('width') == '1' or img.attrs.get('height') == '1' or re.search(r'a8\.net/0\.gif', src)


class Migrator:
    def __init__(self, slug, source, write_images, source_dir=ROOT):
        self.slug, self.source, self.write_images, self.source_dir = slug, source, write_images, source_dir
        self.images = []

    def photo(self, img, caption_nodes):
        src = img.attrs.get('src', '')
        path = urlsplit(src).path if src.startswith('http') else src
        path = path.lstrip('./') if path.startswith('./') else path
        local = (ROOT / path.lstrip('/')) if path.startswith('/') else (ROOT / Path(self.source).parent / path)
        if not local.is_file() and self.source_dir != ROOT:
            local = (self.source_dir / path.lstrip('/')) if path.startswith('/') else (self.source_dir / Path(self.source).parent / path)
        if not local.is_file():
            raise FileNotFoundError(f'{self.slug}: {src}')
        index = len(self.images) + 1
        output = f'images/travel/{self.slug}/photo-{index:02}.webp'
        width, height = self.convert(local, ROOT / output)
        alt = re.sub(r'\s+', ' ', img.attrs.get('alt') or '').strip()
        self.images.append({'index': index, 'output': output, 'width': width, 'height': height, 'alt': alt,
                            'processing': 'original-photo', 'source': '/' + local.relative_to(ROOT).as_posix()})
        small = output.removesuffix('.webp') + '-720.webp'
        tag = el('img', {'data-editorial-image': None, 'src': '/' + output, 'srcset': f'/{small} 720w, /{output} 1440w',
                         'sizes': '(min-width:1100px) 760px, 94vw', 'width': str(width), 'height': str(height), 'alt': alt,
                         'loading': 'lazy', 'decoding': 'async'})
        children = [tag]
        if caption_nodes and ''.join(n if isinstance(n, str) else n.text() for n in caption_nodes).strip():
            children.append(el('figcaption', {}, caption_nodes))
        return el('figure', {'class': 'story-photo'}, children)

    def convert(self, source, target):
        from PIL import Image
        with Image.open(source) as im:
            im = im.convert('RGB')
            width = min(1440, im.width)
            height = round(im.height * width / im.width)
            if self.write_images and not (target.exists() and target.with_name(target.stem + '-720.webp').exists()):
                target.parent.mkdir(parents=True, exist_ok=True)
                im.resize((width, height), Image.LANCZOS).save(target, 'WEBP', quality=80, method=6)
                small_w = min(720, width)
                im.resize((small_w, round(im.height * small_w / im.width)), Image.LANCZOS).save(
                    target.with_name(target.stem + '-720.webp'), 'WEBP', quality=78, method=6)
            return width, height

    def transform(self, node):
        """Return the replacement list for one node."""
        if isinstance(node, Comment):
            return []
        if isinstance(node, str):
            return [node]
        tag, cls = node.tag, node.classes()
        kids = lambda n=node: [x for c in n.children for x in self.transform(c)]
        if tag in ('meta', 'script', 'style', 'noscript', 'link', 'iframe'):
            return []
        if tag == 'i' and any(c.startswith('fa') for c in cls):
            return []
        if {'video-container', 'blog-footer', 'blog-tags', 'blog-share'} & set(cls):
            return []
        if tag == 'div' and any(True for _ in node.find_all(lambda n: n.has('youtube-channel-btn'))) \
                and not any(True for _ in node.find_all(lambda n: n.has('affiliate-btn'))):
            return []
        if tag == 'nav' and 'next-prev-nav' in cls:
            return [x for box in node.find_all(lambda n: n.has('affiliate-box')) for x in self.transform(box)]
        if tag == 'section':
            return kids()
        if 'blog-img-container' in cls:
            img = next(node.find_all(lambda n: n.tag == 'img' and not is_pixel(n)), None)
            caption = next(node.find_all(lambda n: n.has('blog-img-caption')), None)
            return [self.photo(img, kids(caption) if caption else [])] if img else []
        if tag == 'figure':
            img = next(node.find_all(lambda n: n.tag == 'img' and not is_pixel(n)), None)
            caption = next(node.find_all(lambda n: n.tag == 'figcaption'), None)
            return [self.photo(img, kids(caption) if caption else [])] if img else []
        if tag == 'img':
            if is_pixel(node):
                return [el('img', {'class': 'pr-pixel', 'src': node.attrs.get('src', ''), 'width': '1', 'height': '1', 'alt': ''})]
            return [self.photo(node, [])]
        if tag == 'blockquote':
            variant = {'alert-box-quote': 'is-point', 'angry-quote': 'is-voice'}
            extra = ' '.join(variant[c] for c in cls if c in variant)
            return [el('blockquote', {'class': ('story-quote ' + extra).strip()}, kids())]
        if {'affiliate-box', 'simple-affiliate-button-area', 'affiliate-button-section'} & set(cls):
            return [el('div', {'class': 'story-pr'}, kids())]
        if {'pr-notice', 'pr-notice-inline'} & set(cls):
            return [el('span', {'class': 'story-pr-label'}, kids())]
        if 'affiliate-btn' in cls:
            attrs = {k: v for k, v in node.attrs.items() if k in ('href', 'target', 'rel')}
            attrs['class'] = 'story-pr-link' + (' ahamo-ad' if 'ahamo-ad' in cls else '')
            return [el(tag, attrs, kids())]
        if 'trouble-box' in cls:
            return [el('p', {'class': 'story-flag'}, kids())]
        if 'important-box' in cls:
            return [el('div', {'class': 'story-callout'}, kids())]
        if 'box-title' in cls:
            return [el('p', {'class': 'story-callout-title'}, kids())]
        if 'list-attack' in cls:
            return [el('div', {'class': 'story-callout is-list'}, kids())]
        if 'mind-voice' in cls:
            return [el('p', {'class': 'story-aside'}, kids())]
        if 'table-container' in cls:
            return [el('div', {'class': 'story-table'}, kids())]
        keep = [c for c in cls if c in ('good', 'bad', 'highlight', 'course-list', 'gear-list')]
        attrs = {}
        if tag == 'a':
            attrs = {k: v for k, v in node.attrs.items() if k in ('href', 'target', 'rel')}
            if attrs.get('href', '').startswith('#') and len(attrs['href']) <= 1:
                return kids()
            if attrs.get('target') == '_blank':
                rel = set((attrs.get('rel') or '').split()) | {'noopener'}
                attrs['rel'] = ' '.join(sorted(rel))
        elif tag in ('td', 'th') and node.attrs.get('colspan'):
            attrs['colspan'] = node.attrs['colspan']
        if keep:
            attrs['class'] = ' '.join(keep)
        if tag == 'div' and not keep:
            return kids()
        out = el(tag, attrs, kids())
        if tag in ('p', 'li', 'h2', 'h3', 'h4', 'blockquote', 'ul', 'ol', 'figure', 'table') and not out.text().strip() and tag != 'table' and not any(isinstance(c, Node) and c.tag == 'img' for c in out.children):
            return []
        return [out]


def migrate(slug, series, episode, source, metadata, legacy_index, write_images, source_dir=ROOT):
    text = (source_dir / source).read_text(encoding='utf-8-sig')
    if 'class="travel-site' in text:
        raise SystemExit(f'{source} is already rendered by build_travel_articles.py; pass --source-dir with the pre-migration HTML '
                         '(for example a `git worktree` of an earlier commit). docs/travel-legacy-early.json is the frozen result.')
    root = parse(text)
    content = next(root.find_all(lambda n: n.tag == 'article' and n.has('blog-content')))
    h1 = next(root.find_all(lambda n: n.tag == 'h1'))
    title = re.sub(r'\s+', ' ', h1.text()).strip()
    description = next((m.attrs['content'] for m in root.find_all(lambda n: n.tag == 'meta' and n.attrs.get('name') == 'description')), '')
    published = DATE_OVERRIDES.get(slug) or next(t.attrs['datetime'] for t in root.find_all(lambda n: n.tag == 'time' and n.attrs.get('datetime')))[:10]
    ids = re.findall(r'youtube(?:-nocookie)?\.com/embed/([\w-]{11})', text.split('</head>', 1)[-1])
    vid = ids[0] if ids else None
    m = Migrator(slug, source, write_images, source_dir)
    nodes = [x for c in content.children for x in m.transform(c)]
    nodes = [n for n in nodes if not (isinstance(n, str) and not n.strip())]
    lead, sections, current = [], [], None
    for n in nodes:
        if isinstance(n, Node) and n.tag == 'h2':
            current = {'id': f'part-{len(sections) + 1:02}', 'title': re.sub(r'\s+', ' ', n.text()).strip(), 'nodes': []}
            sections.append(current)
        elif current is None:
            lead.append(n)
        else:
            current['nodes'].append(n)
    rows = []
    for sec in sections:
        subheads = []
        for n in sec['nodes']:
            if isinstance(n, Node) and n.tag == 'h3':
                n.attrs['id'] = f"{sec['id']}-{len(subheads) + 1}"
                subheads.append({'id': n.attrs['id'], 'title': re.sub(r'\s+', ' ', n.text()).strip()})
        rows.append({'id': sec['id'], 'title': sec['title'], 'subheads': subheads,
                     'legacyHtml': ''.join(serialize(n) for n in sec['nodes'])})
    lead_html = ''.join(serialize(n) for n in lead)
    tags = [re.sub(r'\s+', ' ', a.text()).strip() for a in content.find_all(lambda n: n.has('blog-tag'))]
    if not tags:  # The Insta360 guide listed its topics in the byline instead of tag links.
        meta_line = next((m.text() for m in root.find_all(lambda n: n.has('blog-meta'))), '')
        tags = [x.strip() for x in (meta_line.split('|')[2] if meta_line.count('|') >= 2 else '').split(',')]
    info = metadata.get(vid, {}) if vid else {}
    modified = None
    for block in re.findall(r'<script\b[^>]*application/ld\+json[^>]*>(.*?)</script>', text, re.S):
        try:
            graph = json.loads(block).get('@graph', [])
        except ValueError:
            continue
        modified = next((n.get('dateModified', '')[:10] for n in graph if n.get('@type') == 'BlogPosting' and n.get('dateModified')), modified)
    url = '/' + source.removesuffix('.html')
    index_row = next((r for r in legacy_index if r['url'] == url), {})
    has_pr = 'story-pr' in lead_html + ''.join(r['legacyHtml'] for r in rows) or 'sponsored' in lead_html + ''.join(r['legacyHtml'] for r in rows)
    return {
        'slug': slug, 'series': series, 'episode': episode, 'file': source, 'title': title,
        'youtubeId': vid, 'youtubeTitle': info.get('title', title), 'uploadDate': info.get('uploadDate'), 'duration': info.get('duration'),
        'summary': SUMMARY_OVERRIDES.get(slug, html.unescape(description)), 'publishedOn': published, 'modifiedOn': max(filter(None, [modified, published])), 'recordedOn': None,
        'tags': list(dict.fromkeys(x for x in tags if x)), 'location': LOCATIONS[series], 'themes': index_row.get('themes', ['tips']), 'leadHtml': lead_html, 'sections': rows,
        'keyFacts': [], 'closing': [], 'isLegacy': True, 'legacyKind': 'early', 'hasPromotion': has_pr,
        'images': [{k: v for k, v in im.items() if k != 'source'} for im in m.images],
        'imageSources': [im['source'] for im in m.images],
        'heroIndex': 1, 'imageStatus': 'complete' if m.images else 'none',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='Parse and report without writing files')
    parser.add_argument('--source-dir', type=Path, default=ROOT, help='Folder holding the pre-migration HTML (default: this clone)')
    args = parser.parse_args()
    metadata = json.loads((ROOT / 'scripts/video_metadata.json').read_text(encoding='utf-8'))
    legacy_index = json.loads((ROOT / 'docs/travel-legacy-index.json').read_text(encoding='utf-8-sig'))
    rows = [migrate(*a, metadata, legacy_index, not args.check, args.source_dir.resolve()) for a in ARTICLES]
    for r in rows:
        print(f"{r['slug']:12} {r['series']:6} ep{r['episode']} {r['publishedOn']} video={r['youtubeId']} photos={len(r['images'])} sections={len(r['sections'])} pr={r['hasPromotion']}")
    if not args.check:
        OUT.write_text(json.dumps({'note': 'Frozen from the published early articles by scripts/migrate_legacy_articles.py. Edit text here; then run build_travel_articles.py.',
                                   'articles': rows}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print('Wrote', OUT.relative_to(ROOT).as_posix())


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
