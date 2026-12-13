from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from apps.curriculum.catalogue import FILE_KEYS
from apps.curriculum.models import InvalidCurriculumFile, store_file


class Command(BaseCommand):
    help = 'Store every <catalogue key>.pdf of a folder in the database, replacing existing ones.'

    def add_arguments(self, parser):
        parser.add_argument('folder', type=Path)

    def handle(self, *args, folder, verbosity, **options):
        folder = Path(folder)
        files = sorted(folder.glob('*.pdf'))
        if not files:
            raise CommandError(f'No PDF files in {folder}')
        unknown = [path.name for path in files if path.stem not in FILE_KEYS]
        if unknown:
            raise CommandError(f'Not in the catalogue: {", ".join(unknown)}')
        for path in files:
            try:
                store_file(path.stem, path.read_bytes())
            except InvalidCurriculumFile as exc:
                raise CommandError(f'{path.name}: {exc.code}') from exc
        if verbosity:
            self.stdout.write(self.style.SUCCESS(f'Stored {len(files)} files.'))
