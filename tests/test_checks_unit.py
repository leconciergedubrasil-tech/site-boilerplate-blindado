import unittest
from pathlib import Path

from tests.helpers import GOOD_HTML, tmpdir, write
import check_encoding
import check_html
import check_assets
import check_worker_url
import check_images
import check_audio
import check_social_meta


class EncodingTests(unittest.TestCase):
    def test_clean_utf8_passes(self):
        with tmpdir() as d:
            write(d, 'a.html', GOOD_HTML)
            self.assertEqual(check_encoding.check(Path(d)), [])

    def test_mojibake_detected(self):
        bad = 'Ã' + '¡'  # "a com acento" lido errado
        with tmpdir() as d:
            write(d, 'a.html', GOOD_HTML.replace('olá', 'ol' + bad))
            self.assertTrue(check_encoding.check(Path(d)))

    def test_invalid_utf8_detected(self):
        with tmpdir() as d:
            write(d, 'a.txt', b'ol\xe1 mundo')
            self.assertTrue(check_encoding.check(Path(d)))

    def test_bom_and_crlf_detected(self):
        with tmpdir() as d:
            write(d, 'a.txt', b'\xef\xbb\xbfoi')
            write(d, 'b.sh', b'echo 1\r\n')
            self.assertGreaterEqual(len(check_encoding.check(Path(d))), 2)

    def test_html_without_charset_detected(self):
        with tmpdir() as d:
            write(d, 'a.html', '<html><head><title>x</title></head></html>')
            self.assertTrue(check_encoding.check(Path(d)))

    def test_own_source_has_no_false_positive(self):
        from tests.helpers import ROOT
        self.assertEqual(check_encoding.check(ROOT), [])


class HtmlTests(unittest.TestCase):
    def test_good_html(self):
        with tmpdir() as d:
            write(d, 'index.html', GOOD_HTML)
            errors, _ = (lambda r: (r[0], r[1]) if isinstance(r, tuple) else (r, []))(
                check_html.check(Path(d)))
            self.assertEqual(errors, [])

    def test_external_script_needs_sri(self):
        html = GOOD_HTML.replace('</body>', '<script src="https://cdn.example.org/x.js"></script></body>')
        with tmpdir() as d:
            write(d, 'index.html', html)
            r = check_html.check(Path(d))
            errors = r[0] if isinstance(r, tuple) else r
            self.assertTrue(errors)

    def test_inline_handler_rejected(self):
        html = GOOD_HTML.replace('<p>', '<p onclick="x()">')
        with tmpdir() as d:
            write(d, 'index.html', html)
            r = check_html.check(Path(d))
            errors = r[0] if isinstance(r, tuple) else r
            self.assertTrue(errors)


class AssetsTests(unittest.TestCase):
    def test_slug_and_size(self):
        with tmpdir() as d:
            write(d, 'assets/ok-file.png', b'x')
            write(d, 'assets/Com Espaco.png', b'x')
            errors, warnings, total = check_assets.check(Path(d))
            self.assertTrue(errors)
            self.assertEqual(total, 2)

    def test_oversize_file(self):
        with tmpdir() as d:
            p = write(d, 'assets/big.bin', b'')
            with open(p, 'wb') as fh:
                fh.truncate(26 * 1024 * 1024)
            errors, _, _ = check_assets.check(Path(d))
            self.assertTrue(any('25' in e for e in errors))


class WorkerUrlTests(unittest.TestCase):
    def test_flags_insecure_and_hardcoded(self):
        with tmpdir() as d:
            write(d, 'js/a.js', "const u = 'http://" + "api.example.org';\n")
            self.assertTrue(check_worker_url.check(Path(d)))

    def test_clean(self):
        with tmpdir() as d:
            write(d, 'js/a.js', "export const x = 1;\n")
            self.assertEqual(check_worker_url.check(Path(d)), [])


class MediaTests(unittest.TestCase):
    def test_images_oversize(self):
        with tmpdir() as d:
            p = write(d, 'assets/a.png', b'')
            with open(p, 'wb') as fh:
                fh.truncate(26 * 1024 * 1024)
            r = check_images.check(Path(d))
            errors = r[0] if isinstance(r, tuple) else r
            self.assertTrue(errors)

    def test_audio_requires_headers(self):
        with tmpdir() as d:
            write(d, 'audio/a.mp3', b'x')
            write(d, '_headers', '/*\n  X-Frame-Options: DENY\n')
            r = check_audio.check(Path(d))
            errors = r[0] if isinstance(r, tuple) else r
            self.assertTrue(errors)

    def test_social_meta_missing(self):
        with tmpdir() as d:
            write(d, 'index.html', GOOD_HTML)
            r = check_social_meta.check(Path(d))
            errors = r[0] if isinstance(r, tuple) else r
            self.assertTrue(errors)


if __name__ == '__main__':
    unittest.main()
