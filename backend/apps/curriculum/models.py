from django.db import models

MAX_FILE_BYTES = 10_000_000


class CurriculumFile(models.Model):
    """
    One syllabus scan or lecture PDF, stored as bytes in the database.

    Not a FileField and not a repository file, for the same reason as
    support.SupportAttachment (ephemeral disk), plus one more: the Git
    repository is public, and these must only reach signed-in users.
    """

    key = models.SlugField(max_length=64, unique=True)  # one of catalogue.FILE_KEYS
    data = models.BinaryField()
    byte_size = models.PositiveIntegerField()
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['key']

    def __str__(self):
        return f'{self.key} ({self.byte_size} B)'


class InvalidCurriculumFile(ValueError):
    """`code` is 'not_pdf' or 'too_large'."""

    def __init__(self, code):
        super().__init__(code)
        self.code = code


def store_file(key, data):
    """Create or replace the PDF behind a catalogue key."""
    if len(data) > MAX_FILE_BYTES:
        raise InvalidCurriculumFile('too_large')
    if not data.startswith(b'%PDF-'):
        raise InvalidCurriculumFile('not_pdf')
    return CurriculumFile.objects.update_or_create(key=key, defaults={'data': data, 'byte_size': len(data)})[0]
