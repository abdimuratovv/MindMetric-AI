"""Atomically publish all three reviewed clusters, retaining frozen versions."""
import os
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from apps.development.content_loader import (
    bundled_contents, import_bundle, publish_module, require_complete_release, retire_archived,
)
from apps.development.translations import validate_release_translations
from apps.development.validation import ContentValidationError


class Command(BaseCommand):
    help = 'Import and publish the reviewed bilingual modules atomically; no accounts or scores.'

    def handle(self, *args, **options):
        if os.environ.get('RENDER') and connection.vendor != 'postgresql':
            raise CommandError('Development release on Render requires persistent PostgreSQL.')
        try:
            with transaction.atomic():
                if connection.vendor == 'postgresql':
                    with connection.cursor() as cursor:
                        cursor.execute('SELECT pg_advisory_xact_lock(%s)', [192837465])
                contents = bundled_contents(cluster=None)
                require_complete_release(contents, (1, 2, 3))
                validate_release_translations(contents)
                results = import_bundle(contents)
                for _, module, _ in results:
                    publish_module(module.pk)
                retired = retire_archived((1, 2, 3))
        except (OSError, ContentValidationError, ValidationError) as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(self.style.SUCCESS(
            f'Development release ready: {len(results)} published modules in clusters 1/2/3, {retired} archived; database={connection.vendor}.'
        ))
