import contextlib
import importlib.util
import io
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import MagicMock, patch

SPEC = importlib.util.spec_from_file_location(
    'postgres_backup', Path(__file__).resolve().parents[1] / 'postgres_backup.py'
)
backup = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(backup)


class BackupTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / 'test.dump'
        self.connection = MagicMock()
        self.environment = {'PGDATABASE': 'target'}

    @contextlib.contextmanager
    def database(self):
        yield self.connection, self.environment

    def archive(self):
        self.path.write_bytes(b'PGDMP-test')
        Path(str(self.path) + '.sha256').write_text(backup.digest(self.path), encoding='ascii')

    def test_existing_export_never_overwritten(self):
        self.path.write_bytes(b'original')
        with self.assertRaises(backup.BackupError), patch.object(backup, 'database') as db:
            backup.backup(self.path)
        db.assert_not_called()
        self.assertEqual(self.path.read_bytes(), b'original')

    def test_existing_checksum_prevents_export(self):
        self.archive()
        self.path.unlink()
        with self.assertRaises(backup.BackupError), patch.object(backup, 'database') as db:
            backup.backup(self.path)
        db.assert_not_called()

    def test_failed_export_removes_partial_file(self):
        with patch.object(backup, 'database', self.database), patch.object(
            backup, 'run_tool', side_effect=backup.BackupError('failed')
        ), self.assertRaises(backup.BackupError):
            backup.backup(self.path)
        self.assertFalse(self.path.exists())

    def test_successful_export_writes_checksum(self):
        def fake_tool(tool, args, env, stdout=None):
            if tool == 'pg_dump':
                stdout.write(b'PGDMP-test')
        with patch.object(backup, 'database', self.database), patch.object(
            backup, 'run_tool', side_effect=fake_tool
        ), contextlib.redirect_stdout(io.StringIO()):
            backup.backup(self.path)
        self.assertEqual(Path(str(self.path) + '.sha256').read_text().strip(),
                         backup.digest(self.path))

    def test_corrupt_archive_rejected_before_connection(self):
        self.archive()
        self.path.write_bytes(b'PGDMP-corrupt')
        with self.assertRaises(backup.BackupError), patch.object(backup, 'database') as db:
            backup.restore(self.path, 'target')
        db.assert_not_called()

    def test_missing_checksum_rejected(self):
        self.path.write_bytes(b'PGDMP-test')
        with self.assertRaises(backup.BackupError):
            backup.restore(self.path, 'target')

    def test_non_custom_archive_rejected(self):
        self.path.write_bytes(b'SELECT 1;')
        with self.assertRaises(backup.BackupError), patch.object(backup, 'run_tool') as run:
            backup.check_archive(self.path, {})
        run.assert_not_called()

    def attempt_restore(self, results, name='target'):
        self.archive()
        self.connection.execute.return_value.fetchone.side_effect = results
        with patch.object(backup, 'database', self.database), patch.object(
            backup, 'check_archive'
        ), patch.object(backup, 'run_tool') as run, contextlib.redirect_stdout(io.StringIO()):
            backup.restore(self.path, name)
        return run

    def test_wrong_target_rejected(self):
        with self.assertRaises(backup.BackupError):
            self.attempt_restore([('different',)])
        self.assertEqual(self.connection.execute.call_count, 1)

    def test_maintenance_database_rejected(self):
        with self.assertRaises(backup.BackupError):
            self.attempt_restore([('postgres',)], 'postgres')

    def test_parallel_restore_rejected(self):
        with self.assertRaises(backup.BackupError):
            self.attempt_restore([('target',), (False,)])
        self.assertEqual(self.connection.execute.call_count, 2)

    def test_populated_target_rejected(self):
        with self.assertRaises(backup.BackupError):
            self.attempt_restore([('target',), (True,), (True,)])

    def test_empty_target_uses_atomic_restore_without_clean(self):
        run = self.attempt_restore([('target',), (True,), (False,)])
        args = run.call_args.args[1]
        self.assertIn('--single-transaction', args)
        self.assertIn('--exit-on-error', args)
        self.assertIn('--no-password', args)
        self.assertNotIn('--clean', args)
        self.assertNotIn('--create', args)

    def test_subprocess_never_exposes_stderr(self):
        with patch.object(backup.shutil, 'which', return_value='pg_dump'), patch.object(
            backup.subprocess, 'run', return_value=subprocess.CompletedProcess([], 1)
        ) as run, self.assertRaises(backup.BackupError) as error:
            backup.run_tool('pg_dump', ['--no-password'], {'PGPASSWORD': 'private'})
        self.assertNotIn('private', str(error.exception))
        self.assertNotIn('private', str(run.call_args.args))
        self.assertEqual(run.call_args.kwargs['stderr'], subprocess.DEVNULL)
        self.assertEqual(run.call_args.kwargs['stdin'], subprocess.DEVNULL)

    def test_url_transferred_only_through_child_environment(self):
        import psycopg
        url = 'postgresql://operator:private@localhost/target'
        with patch.dict(os.environ, {'DATABASE_URL': url, 'PGHOSTADDR': 'wrong'}, clear=True), \
                patch.object(psycopg, 'connect') as connect:
            with backup.database() as (_, env):
                self.assertEqual(env['PGDATABASE'], 'target')
                self.assertEqual(env['PGPASSWORD'], 'private')
                self.assertEqual(env['PGSSLMODE'], 'require')
                self.assertNotIn('PGHOSTADDR', env)
                self.assertNotIn('DATABASE_URL', env)
            connect.assert_called_once()

    def test_missing_url_and_sqlite_refused(self):
        for url in ('', 'sqlite:///db.sqlite3'):
            with self.subTest(url=url), patch.dict(os.environ, {'DATABASE_URL': url}), \
                    self.assertRaises(backup.BackupError):
                with backup.database():
                    self.fail('must not connect')

    def test_insecure_ssl_refused(self):
        with patch.dict(os.environ, {
            'DATABASE_URL': 'postgresql://operator:private@localhost/target?sslmode=disable'
        }), self.assertRaises(backup.BackupError):
            with backup.database():
                self.fail('must not connect')


if __name__ == '__main__':
    unittest.main()
