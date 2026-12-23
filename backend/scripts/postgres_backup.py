"""Safe, non-interactive PostgreSQL export/restore using DATABASE_URL only."""

import argparse
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys


class BackupError(Exception):
    pass


def run_tool(tool, arguments, env, stdout=subprocess.DEVNULL):
    executable = shutil.which(tool)
    if not executable:
        raise BackupError(f'{tool} is required on PATH; install PostgreSQL client tools.')
    # Never forward stderr: libpq and archive errors can contain credentials or data.
    result = subprocess.run(
        [executable, *arguments], env=env, stdin=subprocess.DEVNULL,
        stdout=stdout, stderr=subprocess.DEVNULL, check=False,
    )
    if result.returncode:
        raise BackupError(f'{tool} failed; details suppressed to protect secrets/data. '
                          'Check connectivity, permissions, TLS and client/server versions.')


@contextmanager
def database():
    import psycopg
    from psycopg.conninfo import conninfo_to_dict, make_conninfo

    url = os.environ.get('DATABASE_URL', '')
    if not url.startswith(('postgres://', 'postgresql://')):
        raise BackupError('Set DATABASE_URL to a PostgreSQL URL in the process environment.')
    try:
        params = conninfo_to_dict(url)
    except psycopg.Error:
        raise BackupError('DATABASE_URL is invalid.') from None
    if not all(params.get(key) for key in ('host', 'dbname', 'user')):
        raise BackupError('DATABASE_URL must explicitly identify host, database and user.')
    # Match Django ssl_require=True; never silently downgrade encryption.
    if params.get('sslmode', 'require') not in ('require', 'verify-ca', 'verify-full'):
        raise BackupError('DATABASE_URL must use sslmode=require, verify-ca or verify-full.')
    params.setdefault('sslmode', 'require')
    params.setdefault('connect_timeout', '15')
    conninfo = make_conninfo(**params)
    # No URL/password in process argv, logs, files or prompts. Child-only libpq
    # environment; remove ambient PG* variables to prevent misrouting.
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith('PG') and k != 'DATABASE_URL'}
    env_names = {item.keyword.decode(): item.envvar.decode()
                 for item in psycopg.pq.Conninfo.get_defaults() if item.envvar}
    if any(key not in env_names for key in params):
        raise BackupError('DATABASE_URL contains an unsupported connection parameter.')
    env.update({env_names[key]: value for key, value in params.items()})
    try:
        with psycopg.connect(conninfo, autocommit=True) as connection:
            yield connection, env
    except psycopg.Error:
        raise BackupError('Database operation failed; connection details suppressed. '
                          'Check DATABASE_URL, TLS and database availability.') from None


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def check_archive(path, env):
    with path.open('rb') as stream:
        if stream.read(5) != b'PGDMP':
            raise BackupError('Expected a pg_dump custom-format archive (PGDMP).')
    run_tool('pg_restore', ['--list', str(path)], env)


def backup(path):
    checksum = Path(str(path) + '.sha256')
    if path.exists() or checksum.exists():
        raise BackupError('Output or checksum already exists; choose a new filename.')
    # Parent must already exist so its storage location and permissions are deliberate.
    created = []
    try:
        with database() as (_, env):
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            created.append(path)
            with os.fdopen(fd, 'wb') as output:
                run_tool('pg_dump', ['--format=custom', '--no-owner', '--no-privileges',
                                    '--no-password'], env, stdout=output)
                output.flush()
                os.fsync(output.fileno())
            check_archive(path, env)
            fd = os.open(checksum, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            created.append(checksum)
            with os.fdopen(fd, 'w', encoding='ascii') as output:
                output.write(digest(path) + '\n')
    except BaseException:
        for item in reversed(created):
            item.unlink(missing_ok=True)
        raise
    print('Backup and SHA-256 created. A restore drill is still required.')


EMPTY_DATABASE_SQL = """
SELECT
    EXISTS (SELECT 1 FROM pg_namespace
            WHERE nspname <> 'public' AND nspname <> 'information_schema'
              AND nspname !~ '^pg_')
 OR EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname <> 'information_schema' AND n.nspname !~ '^pg_')
 OR EXISTS (SELECT 1 FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace
            WHERE n.nspname <> 'information_schema' AND n.nspname !~ '^pg_')
 OR EXISTS (SELECT 1 FROM pg_type t JOIN pg_namespace n ON n.oid = t.typnamespace
            WHERE n.nspname <> 'information_schema' AND n.nspname !~ '^pg_')
 OR EXISTS (SELECT 1 FROM pg_extension WHERE extname <> 'plpgsql')
"""


def restore(path, confirm_target):
    checksum = Path(str(path) + '.sha256')
    if not checksum.is_file():
        raise BackupError('Required .sha256 file is missing.')
    expected = checksum.read_text(encoding='ascii').strip()
    if len(expected) != 64 or expected != digest(path):
        raise BackupError('SHA-256 mismatch; restore refused.')
    with database() as (connection, env):
        check_archive(path, env)
        name = connection.execute('SELECT current_database()').fetchone()[0]
        if confirm_target != name:
            raise BackupError('Restore requires --confirm-target matching the target database name.')
        if name in ('postgres', 'template0', 'template1'):
            raise BackupError('Restoring into a maintenance/template database is forbidden.')
        # Serialize this tool's restores. Applications must also be stopped: they
        # do not participate in this advisory lock. No --clean / --create / force.
        locked = connection.execute(
            'SELECT pg_try_advisory_lock(7284619032541)'
        ).fetchone()[0]
        if not locked:
            raise BackupError('Another restore is running; restore refused.')
        if connection.execute(EMPTY_DATABASE_SQL).fetchone()[0]:
            raise BackupError('Target is not empty; restore refused. Use a new empty database.')
        run_tool('pg_restore', ['--dbname=', '--single-transaction', '--exit-on-error',
                               '--no-owner', '--no-privileges', '--no-password', str(path)], env)
    print('Restore committed. Run Django migration checks before starting the application.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    export = commands.add_parser('backup', help='Export to a new custom-format archive.')
    export.add_argument('file', type=Path)
    load = commands.add_parser('restore', help='Restore a trusted archive into an empty database.')
    load.add_argument('file', type=Path)
    load.add_argument('--confirm-target', required=True, help='Exact target database name, no URL.')
    args = parser.parse_args()
    try:
        path = args.file.resolve()
        if args.command == 'backup':
            backup(path)
        else:
            restore(path, args.confirm_target)
    except (BackupError, OSError, UnicodeError, ImportError):
        # Never render arbitrary exception text; it can include connection strings.
        error = sys.exception()
        message = str(error) if isinstance(error, BackupError) else (
            'Operation failed. Check file access and install backend requirements; details suppressed.'
        )
        print(message, file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print('Interrupted. Verify target state before retrying.', file=sys.stderr)
        return 130
    return 0


if __name__ == '__main__':
    sys.exit(main())
