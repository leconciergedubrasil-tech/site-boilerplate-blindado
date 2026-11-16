import io
import json
import subprocess
import tarfile
import unittest
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

from tests.helpers import GOOD_HTML, ROOT, tmpdir, write
import build
import backup_hibrido as bk
import restore_drill as rd


class BuildTests(unittest.TestCase):
    def test_validate_worker_url(self):
        self.assertEqual(build.validate_worker_url(''), '')
        self.assertEqual(build.validate_worker_url('https://w.example.org/'), 'https://w.example.org')
        for bad in ('http://w.example.org', 'ftp://x', 'javascript:alert(1)', 'https://a b'):
            with self.assertRaises(build.BuildError):
                build.validate_worker_url(bad)

    def test_env_js_escapes(self):
        js = build.render_env_js('https://w.example.org')
        self.assertIn('__WORKER_URL__', js)
        self.assertIn('https://w.example.org', js)

    def test_require_worker_url(self):
        with tmpdir() as d, tmpdir() as o:
            write(d, 'index.html', GOOD_HTML)
            with self.assertRaises(build.BuildError):
                build.build(Path(d), Path(o) / 'dist', '', require_worker_url=True)

    def test_real_repo_excludes_internals(self):
        with tmpdir() as o:
            out = Path(o) / 'dist'
            build.build(ROOT, out, 'https://w.example.org')
            names = {p.name for p in out.iterdir()}
            for forbidden in ('scripts', 'docs', 'prompts', 'tests', 'worker', '.github', 'backups'):
                self.assertNotIn(forbidden, names)
            self.assertTrue((out / 'index.html').is_file())
            self.assertIn('https://w.example.org', (out / 'js' / 'env.js').read_text(encoding='utf-8'))


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def opener_for(payload):
    def _open(request, timeout=0):
        return FakeResponse(json.dumps(payload).encode())
    return _open


class B2KeyTests(unittest.TestCase):
    GOOD = {'capabilities': ['listFiles', 'readFiles', 'writeFiles'], 'bucketName': 'bkt'}

    def test_safe_key(self):
        bk.assert_key_is_safe(self.GOOD, 'bkt')

    def test_dangerous_capability(self):
        for cap in bk.FORBIDDEN_CAPABILITIES:
            bad = dict(self.GOOD, capabilities=self.GOOD['capabilities'] + [cap])
            with self.assertRaises(bk.BackupError):
                bk.assert_key_is_safe(bad, 'bkt')

    def test_missing_capability_unrestricted_or_wrong_bucket(self):
        with self.assertRaises(bk.BackupError):
            bk.assert_key_is_safe({'capabilities': ['listFiles'], 'bucketName': 'bkt'}, 'bkt')
        with self.assertRaises(bk.BackupError):
            bk.assert_key_is_safe(dict(self.GOOD, bucketName=None), 'bkt')
        with self.assertRaises(bk.BackupError):
            bk.assert_key_is_safe(self.GOOD, 'outro')

    def test_fetch_parses_v3(self):
        info = bk.fetch_b2_key_info('id', 'key', opener_for({'apiInfo': {'storageApi': self.GOOD}}))
        self.assertEqual(info['bucketName'], 'bkt')

    def test_fetch_errors_are_safe(self):
        def http_error(request, timeout=0):
            raise urllib.error.HTTPError('u', 401, 'x', {}, None)
        with self.assertRaises(bk.BackupError) as ctx:
            bk.fetch_b2_key_info('id', 'SEGREDO', http_error)
        self.assertNotIn('SEGREDO', str(ctx.exception))
        with self.assertRaises(bk.BackupError):
            bk.fetch_b2_key_info('id', 'k', opener_for({'x': 1}))


def make_project(root: Path):
    write(root, 'index.html', GOOD_HTML)
    write(root, 'assets/a.txt', 'a')
    write(root, 'assets/b.txt', 'b')
    for cmd in (['git', 'init', '-q'], ['git', 'add', '.'],
                ['git', '-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'x']):
        subprocess.run(cmd, cwd=root, check=True, capture_output=True)


class BackupFlowTests(unittest.TestCase):
    def test_dry_run_creates_verifiable_snapshot(self):
        with tmpdir() as d:
            root = Path(d)
            make_project(root)
            snap = bk.create_backup('proj', root, 'bkt', dry_run=True,
                                    now=datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc))
            self.assertEqual(snap.name, '20260102-030405')
            for name in ('codigo.tar.gz', 'assets.tar.gz', 'repo.bundle', bk.CHECKSUM_FILE):
                self.assertTrue((snap / name).is_file(), name)
            ok, msgs = rd.drill(snap, root / 'assets')
            self.assertTrue(ok, msgs)
            with tarfile.open(snap / 'codigo.tar.gz') as tar:
                joined = ' '.join(tar.getnames())
            self.assertNotIn('backups/', joined)
            self.assertNotIn('.git/', joined)

    def test_invalid_project_name(self):
        with tmpdir() as d:
            with self.assertRaises(bk.BackupError):
                bk.create_backup('a/b', Path(d), 'bkt', dry_run=True)

    def test_unsafe_key_aborts_before_any_upload(self):
        calls = []

        def runner(cmd, **kw):
            calls.append(cmd)
            return subprocess.CompletedProcess(cmd, 0, stdout='id\nkey\n', stderr='')

        with tmpdir() as d:
            root = Path(d)
            make_project(root)
            orig_creds, orig_fetch = bk.get_b2_credentials, bk.fetch_b2_key_info
            bk.get_b2_credentials = lambda runner=None: ('id', 'key')
            bk.fetch_b2_key_info = lambda *a, **k: {
                'capabilities': ['listFiles', 'readFiles', 'writeFiles', 'deleteFiles'],
                'bucketName': 'bkt'}
            try:
                with self.assertRaises(bk.BackupError):
                    bk.create_backup('proj', root, 'bkt', runner=runner)
            finally:
                bk.get_b2_credentials, bk.fetch_b2_key_info = orig_creds, orig_fetch
            self.assertFalse(any('copy' in c or 'sync' in c for c in calls))
            self.assertFalse((root / 'backups').exists())


class RestoreDrillTests(unittest.TestCase):
    def _snapshot(self, root):
        make_project(root)
        return bk.create_backup('proj', root, 'bkt', dry_run=True)

    def test_detects_tampering(self):
        with tmpdir() as d:
            snap = self._snapshot(Path(d))
            with open(snap / 'codigo.tar.gz', 'ab') as fh:
                fh.write(b'lixo')
            ok, msgs = rd.drill(snap)
            self.assertFalse(ok)
            self.assertTrue(any('hash divergente' in m for m in msgs))

    def test_missing_manifest(self):
        with tmpdir() as d:
            snap = self._snapshot(Path(d))
            (snap / bk.CHECKSUM_FILE).unlink()
            ok, _ = rd.drill(snap)
            self.assertFalse(ok)

    def test_manifest_path_traversal_rejected(self):
        with tmpdir() as d:
            snap = self._snapshot(Path(d))
            (snap / bk.CHECKSUM_FILE).write_text('0' * 64 + '  ../x\n', encoding='utf-8')
            self.assertTrue(rd.verify_checksums(snap))

    def test_cli_local(self):
        with tmpdir() as d:
            snap = self._snapshot(Path(d))
            self.assertEqual(rd.main(['--local', str(snap)]), 0)


if __name__ == '__main__':
    unittest.main()
