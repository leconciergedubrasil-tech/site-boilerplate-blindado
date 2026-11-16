import subprocess
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from tests.helpers import GOOD_HTML, ROOT, tmpdir, write
import smoke_test

SEC = {
    'Content-Security-Policy': "default-src 'self'",
    'Strict-Transport-Security': 'max-age=31536000',
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'no-referrer',
}


def serve(with_headers: bool):
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            body = GOOD_HTML.encode()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            if with_headers:
                for k, v in SEC.items():
                    self.send_header(k, v)
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass

    server = HTTPServer(('127.0.0.1', 0), H)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


class SmokeTests(unittest.TestCase):
    def test_site_with_headers_ok(self):
        s = serve(True)
        try:
            errors = smoke_test.check_site(f"http://127.0.0.1:{s.server_port}")
            self.assertEqual(errors, [])
        finally:
            s.shutdown(); s.server_close()

    def test_site_without_headers_fails(self):
        s = serve(False)
        try:
            self.assertTrue(smoke_test.check_site(f"http://127.0.0.1:{s.server_port}"))
        finally:
            s.shutdown(); s.server_close()

    def test_unreachable(self):
        self.assertTrue(smoke_test.check_site("http://127.0.0.1:9"))


class RunChecksIntegration(unittest.TestCase):
    def _run(self, root):
        return subprocess.run(['bash', str(ROOT / 'scripts' / 'run-checks.sh'), str(root)],
                              capture_output=True, text=True)

    def test_real_repo_passes(self):
        r = self._run(ROOT)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_bad_tree_fails(self):
        with tmpdir() as d:
            write(d, 'index.html', '<html><head></head></html>')
            r = self._run(Path(d))
            self.assertNotEqual(r.returncode, 0)


class EndToEnd(unittest.TestCase):
    def test_build_backup_restore_on_real_repo(self):
        with tmpdir() as d:
            work = Path(d) / 'copy'
            subprocess.run(['cp', '-r', str(ROOT), str(work)], check=True)
            subprocess.run(['rm', '-rf', str(work / 'dist'), str(work / 'backups')], check=True)
            b = subprocess.run(['python3', str(work / 'scripts/build.py')], cwd=work,
                               capture_output=True, text=True)
            self.assertEqual(b.returncode, 0, b.stdout + b.stderr)
            k = subprocess.run(['python3', str(work / 'scripts/backup_hibrido.py'), 'proj',
                                '--bucket', 'bkt', '--dry-run'], cwd=work,
                               capture_output=True, text=True)
            self.assertEqual(k.returncode, 0, k.stdout + k.stderr)
            snap = next((work / 'backups').iterdir())
            r = subprocess.run(['python3', str(work / 'scripts/restore_drill.py'),
                                '--local', str(snap)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == '__main__':
    unittest.main()
