"""Turn a finished Japanese page into static English, with the same rules as assets/i18n.js.

The dictionaries are i18n/en/common.json and i18n/en/pages/<page>.json. Only text and a few
attributes change; every tag is written back exactly as it was. Standard library only.
"""
from __future__ import annotations

import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re

DICTIONARY = Path(__file__).resolve().parents[1] / 'i18n/en'
JP = re.compile(r'[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff66-\uff9f]')
SKIP = {'script', 'style', 'noscript', 'template', 'textarea', 'iframe', 'canvas', 'svg', 'math', 'object', 'video', 'audio'}
INLINE = {'a', 'abbr', 'b', 'bdi', 'bdo', 'br', 'cite', 'code', 'data', 'dfn', 'em', 'font', 'i', 'img', 'kbd', 'mark', 'picture', 'q',
          'rp', 'rt', 'ruby', 's', 'samp', 'small', 'source', 'span', 'strong', 'sub', 'sup', 'svg', 'time', 'u', 'var', 'wbr'}
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}
ATTRS = ('title', 'alt', 'aria-label', 'placeholder')


class Node:
    def __init__(self, kind, raw='', name='', attrs=None):
        self.kind, self.raw, self.name, self.attrs, self.end, self.children = kind, raw, name, dict(attrs or []), '', []

    def write(self):
        return self.raw + ''.join(c.write() for c in self.children) + self.end


class Tree(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.root = Node('root')
        self.stack = [self.root]
        self.feed(text)
        self.close()

    def add(self, node):
        self.stack[-1].children.append(node)
        return node

    def text(self, raw):
        last = self.stack[-1].children[-1:] or [None]
        if last[0] is not None and last[0].kind == 'text':
            last[0].raw += raw
        else:
            self.add(Node('text', raw))

    def handle_starttag(self, tag, attrs):
        node = self.add(Node('el', self.get_starttag_text(), tag, attrs))
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.add(Node('el', self.get_starttag_text(), tag, attrs))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].name == tag:
                self.stack[i].end = f'</{tag}>'
                del self.stack[i:]
                return

    def handle_data(self, data): self.text(data)
    def handle_entityref(self, name): self.text(f'&{name};')
    def handle_charref(self, name): self.text(f'&#{name};')
    def handle_comment(self, data): self.add(Node('raw', f'<!--{data}-->'))
    def handle_decl(self, decl): self.add(Node('raw', f'<!{decl}>'))


def norm(s):
    return ' '.join(html.unescape(s).split())


def load_words(page):
    words = {}
    for file in (DICTIONARY / 'common.json', DICTIONARY / f'pages/{page}.json'):
        if file.exists():
            words.update(json.loads(file.read_text(encoding='utf-8')).get('text', {}))
    return words


def as_text(v):
    return v if isinstance(v, str) else (v['t'] if v.get('t') is not None else html.unescape(re.sub(r'<[^>]+>', '', v.get('h', ''))))


def as_html(v):
    return v if isinstance(v, str) else (v['h'] if v.get('h') is not None else html.escape(v.get('t', ''), quote=False))


def english(markup, page, missing=None):
    """Returns the English markup. Japanese text without a translation is added to `missing`."""
    words, tree = load_words(page), Tree(markup)
    missing = missing if missing is not None else []

    def look(key):
        if key not in words:
            missing.append(key)
            return None
        return words[key]

    def skipped(n):
        return n.name in SKIP or 'data-i18n-skip' in n.attrs or n.attrs.get('translate') == 'no'

    def block(el):
        if not any(c.kind == 'text' and c.raw.strip() for c in el.children):
            return None
        texts, parts, state = [], [], {'ok': True, 'risky': False}

        def walk(p):
            for n in p.children:
                if n.kind == 'text':
                    if n.raw.strip():
                        texts.append(n)
                    parts.append(n.raw)
                elif n.kind == 'el' and n.name != 'svg':
                    if n.name not in INLINE or skipped(n):
                        state['ok'] = False
                        return
                    if n.attrs.get('id') or 'data-i18n-keep' in n.attrs:
                        state['risky'] = True
                    walk(n)
        walk(el)
        s = ''.join(parts)
        if not state['ok'] or not JP.search(s) or (len(texts) > 1 and state['risky']):
            return None
        return norm(s), texts

    def put(node, value):
        lead, tail = re.match(r'\s*', node.raw)[0], re.search(r'\s*$', node.raw)[0]
        node.raw = lead + html.escape(value, quote=False) + tail

    def scan(el):
        info = block(el)
        if info:
            v = look(info[0])
            if v is None:
                return
            if len(info[1]) == 1 and '<' not in (v if isinstance(v, str) else v.get('t') or '<'):
                put(info[1][0], as_text(v))
            else:
                el.children = [Node('raw', as_html(v))]
            return
        for n in el.children:
            if n.kind == 'text':
                if JP.search(n.raw):
                    v = look(norm(n.raw))
                    if v is not None:
                        put(n, as_text(v))
            elif n.kind == 'el' and not skipped(n):
                scan(n)

    def attributes(el):
        if el.kind != 'el' and el.kind != 'root':
            return
        if 'data-i18n-skip' in el.attrs or el.attrs.get('translate') == 'no':
            return
        for name in ATTRS:
            v = el.attrs.get(name)
            if v and JP.search(v):
                new = look(norm(v))
                if new is not None:
                    el.raw = re.sub(rf'(\s{name}=)("[^"]*"|\'[^\']*\')', lambda m: m[1] + '"' + html.escape(as_text(new)) + '"', el.raw, count=1)
        if el.name not in SKIP:
            for c in el.children:
                attributes(c)
    attributes(tree.root)
    scan(tree.root)
    return tree.root.write()
