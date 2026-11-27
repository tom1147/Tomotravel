"""Regression checks for repeated Netlify builds and protected local output."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import os
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import build_production


class BuildProductionTests(unittest.TestCase):
    def setUp(self):
        # All fixture files, including mock media, stay outside the real clone.
        self.temp = tempfile.TemporaryDirectory(prefix='tomotravel-build-test-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'checkout'
        self.root.mkdir()
        (self.root / 'index.html').write_text('first version', encoding='utf-8')
        (self.root / 'scripts').mkdir()
        self.assets = Path(self.temp.name) / 'external-assets'
        self.assets.mkdir()
        (self.assets / 'hero.webp').write_bytes(b'verified asset fixture')
        self.data = {'directory': '_design-assets/test', 'files': {
            'hero': {'file': 'hero.webp', 'bytes': 22}}}
        self.output = self.root / 'dist'
        for mock in [patch.object(build_production, 'ROOT', self.root),
                     patch.object(build_production, 'ensure_assets', return_value=(self.assets, self.data)),
                     patch.dict(os.environ, {'NETLIFY': 'true'})]:
            mock.start()
            self.addCleanup(mock.stop)
        self.checks = patch.object(build_production.subprocess, 'run').start()
        self.addCleanup(patch.stopall)

    def build(self, output=None):
        with redirect_stdout(StringIO()):
            return build_production.build(output or self.output)

    def test_repeated_build_replaces_output_and_removes_stale_files(self):
        self.build()
        (self.output / 'removed-page.html').write_text('stale', encoding='utf-8')
        (self.root / 'index.html').write_text('second version', encoding='utf-8')
        self.build()
        self.assertEqual((self.output / 'index.html').read_text(), 'second version')
        self.assertFalse((self.output / 'removed-page.html').exists())
        self.assertFalse((self.output / 'dist').exists())
        self.assertEqual((self.output / '_design-assets/test/hero.webp').read_bytes(),
                         (self.assets / 'hero.webp').read_bytes())
        self.assertEqual((self.root / 'index.html').read_text(), 'second version')

    def test_failed_validation_preserves_existing_output(self):
        self.build()
        self.checks.side_effect = subprocess.CalledProcessError(1, 'verify_seo.py')
        with self.assertRaises(subprocess.CalledProcessError):
            self.build()
        self.assertEqual((self.output / 'index.html').read_text(), 'first version')

    def test_cloudflare_game_is_not_copied_to_netlify(self):
        game = self.root / 'TomoGame_V1.0'
        game.mkdir()
        (game / 'index.html').write_text('Cloudflare-only game', encoding='utf-8')
        (self.root / '_redirects').write_text('/tomogame_v1.0 https://tomo-travel-game.pages.dev/ 301!\n', encoding='utf-8')
        self.build()
        self.assertFalse((self.output / 'TomoGame_V1.0').exists())
        self.assertFalse((self.output / 'tomogame_v1.0').exists())
        self.assertIn('tomo-travel-game.pages.dev', (self.output / '_redirects').read_text())

    def test_adsense_is_only_added_at_the_end_of_eligible_blog_articles(self):
        pages = {
            'blog/takanawa-01.html': ('story-prose', True),
            'blog/cebu1st1.html': ('blog-content', True),
            'blog/manila2-03.html': ('story-prose', False),
            'blog/cebu1st2.html': ('blog-content', False),
            'blog/series-takanawa.html': ('post-card', False),
            'blog.html': ('post-card', False),
            'cebu2nd1.html': ('blog-content', False),
            'index.html': ('blog-content', False),
            'ktv/lex.html': ('blog-content', False),
            'games/index.html': ('blog-content', False),
        }
        for relative, (article_class, _) in pages.items():
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                f'<html><head></head><body><article class="{article_class}">'
                '<p>Article text</p><nav>Next article</nav></article>'
                '<footer>Site footer</footer></body></html>',
                encoding='utf-8',
            )

        self.build()

        for relative, (_, eligible) in pages.items():
            with self.subTest(page=relative):
                output = (self.output / relative).read_text(encoding='utf-8')
                if eligible:
                    self.assertEqual(output.count('adsbygoogle.js?client='), 1)
                    self.assertEqual(output.count('data-ad-slot='), 1)
                    self.assertLess(output.index('</nav>'), output.index('data-ad-slot='))
                    self.assertLess(output.index('data-ad-slot='), output.index('</article>'))
                else:
                    self.assertEqual(output, (self.root / relative).read_text(encoding='utf-8'))

    def test_new_blog_articles_are_eligible_without_registering_a_path(self):
        pages = {
            'blog/later/arrival.html': ('<title>空港から街へ</title>', '', '<h2>町歩き</h2><p>道沿いにKTVの看板があった。</p>', True),
            'blog/later/jtv.html': ('<title>ＪＴＶ訪問記</title>', '', '<h2>店の様子</h2>', False),
            'blog/later/lounge.html': ('<title>夜の記録</title>', '', '<h2>K・T・Vの店内へ</h2>', False),
            'blog/later/night.html': ('<meta content="KTVの店内を取材" name="description">', '', '<h2>夜の記録</h2>', False),
            'blog/later/visit.html': ('<title>夜の記録</title>', '', '<p>ホテル近くのKTVに入りました。</p>', False),
            'blog/later/venue.html': ('<title>夜の記録</title>', 'data-adsense="off"', '<h2>撮影の様子</h2>', False),
            'blog/index.html': ('<title>ブログ一覧</title>', '', '<h2>記事一覧</h2>', False),
        }
        for relative, (head, attributes, content, _) in pages.items():
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                f"<html><head>{head}</head><body><article {attributes} class='story-prose layout'>"
                f'{content}<nav>次の記事</nav></article></body></html>',
                encoding='utf-8',
            )

        self.build()

        for relative, (_, _, _, eligible) in pages.items():
            with self.subTest(page=relative):
                source = (self.root / relative).read_text(encoding='utf-8')
                output = (self.output / relative).read_text(encoding='utf-8')
                if eligible:
                    self.assertEqual(output.count('data-ad-slot='), 1)
                    self.assertLess(output.index('</nav>'), output.index('data-ad-slot='))
                    self.assertLess(output.index('data-ad-slot='), output.index('</article>'))
                else:
                    self.assertEqual(output, source)

    def test_netlify_does_not_clear_other_directories(self):
        for output in [self.root, self.root / 'other', Path(self.temp.name) / 'local-output']:
            with self.subTest(output=output):
                output.mkdir(exist_ok=True)
                sentinel = output / 'keep.txt'
                sentinel.write_text('keep', encoding='utf-8')
                with self.assertRaises(ValueError):
                    self.build(output)
                self.assertEqual(sentinel.read_text(), 'keep')

    def test_local_nonempty_output_and_in_clone_builds_stay_protected(self):
        with patch.dict(os.environ, {'NETLIFY': 'false'}):
            output = Path(self.temp.name) / 'local-output'
            output.mkdir()
            sentinel = output / 'keep.txt'
            sentinel.write_text('keep', encoding='utf-8')
            for target in [output, self.output]:
                with self.subTest(target=target), self.assertRaises(ValueError):
                    self.build(target)
            self.assertEqual(sentinel.read_text(), 'keep')
            self.assertFalse(self.output.exists())


if __name__ == '__main__':
    unittest.main()
