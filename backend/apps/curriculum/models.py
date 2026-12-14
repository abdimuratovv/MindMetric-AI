from django.db import models

MAX_FILE_BYTES = 10_000_000


class CurriculumFile(models.Model):
    """
    One syllabus scan or lecture PDF, stored as bytes in the database.

    Not a FileField and not a repository file, for the same reason as
    support.SupportAttachment (ephemeral disk), plus one more: the Git
    repository is public, and these must only reach signed-in staff.
    """

    key = models.SlugField(max_length=64, unique=True)  # one of catalogue.FILE_KEYS
    data = models.BinaryField()
    byte_size = models.PositiveIntegerField()
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['key']

    def __str__(self):
        return f'{self.key} ({self.byte_size} B)'


class IndependentTopic(models.Model):
    """
    One independent-work topic of a syllabus, maintained by teachers.

    `module_key` is the platform module that covers the topic ('' when there is
    none yet). It is a key, not a foreign key, because a module has many
    versions and may be withdrawn while the topic stays in the syllabus.
    """

    subject = models.SlugField(max_length=32)  # one of catalogue.SUBJECTS
    semester = models.PositiveSmallIntegerField()
    position = models.PositiveSmallIntegerField()
    title_uz = models.CharField(max_length=300)
    title_ru = models.CharField(max_length=300, blank=True, default='')
    hours = models.PositiveSmallIntegerField()
    module_key = models.SlugField(max_length=64, blank=True, default='')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['subject', 'semester', 'position', 'pk']

    def __str__(self):
        return f'{self.subject}-{self.semester}: {self.title_uz}'

    def move_to_end(self):
        """Put the topic last in its semester; the caller saves it."""
        last = type(self).objects.filter(subject=self.subject, semester=self.semester).aggregate(value=models.Max('position'))
        self.position = (last['value'] or 0) + 1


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
