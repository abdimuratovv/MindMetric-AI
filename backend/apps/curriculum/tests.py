import tempfile
from pathlib import Path
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.development.models import DevelopmentModule

from .catalogue import FILE_KEYS, SUBJECTS
from .models import CurriculumFile, store_file

PDF = b'%PDF-1.4 test'
URL = '/api/curriculum/'
FILE_URL = '/api/curriculum/files/hisob-1-14/'


def client_for(role):
    user = User.objects.create_user(email=f'{role}@university.edu', password='x', role=role)
    client = APIClient()
    client.force_authenticate(user)
    return client


def upload(data=PDF):
    return {'file': SimpleUploadedFile('a.pdf', data)}


class CatalogueTests(TestCase):
    def test_matches_the_lecture_counts_and_hours_of_the_syllabi(self):
        counts = {s['key']: [len(x['lectures']) for x in s['semesters']] for s in SUBJECTS}
        self.assertEqual(counts, {'dasturlash': [15, 9], 'hisob': [21, 21]})
        self.assertEqual(len(FILE_KEYS), 69)  # 66 lectures + 3 syllabi
        for subject in SUBJECTS:
            hours = subject['hours']
            self.assertEqual(sum(len(x['lectures']) for x in subject['semesters']) * 2, hours['lectures'])
            self.assertEqual(hours['lectures'] + hours['practice'] + hours['independent'], hours['total'])

    def test_every_linked_module_exists_in_the_platform_content(self):
        content = Path(__file__).resolve().parents[1] / 'development/content'
        existing = {path.name.split('.')[0] for path in content.glob('cluster*/*.json')}
        linked = {module for s in SUBJECTS for x in s['semesters'] for rows in x['modules'].values() for module, _ in rows}
        linked |= {module for s in SUBJECTS for _, module in s['methods']}
        self.assertEqual(linked - existing, set())


class CurriculumApiTests(TestCase):
    def test_anonymous_visitors_get_neither_the_list_nor_a_file(self):
        store_file('hisob-1-14', PDF)
        self.assertEqual(APIClient().get(URL).status_code, 401)
        self.assertEqual(APIClient().get(FILE_URL).status_code, 401)
        self.assertEqual(APIClient().put(FILE_URL, upload(), format='multipart').status_code, 401)

    def test_every_role_can_read(self):
        store_file('hisob-1-14', PDF)
        for role in ('student', 'teacher', 'admin'):
            client = client_for(role)
            lectures = client.get(URL, HTTP_X_LANGUAGE='uz').json()[1]['semesters'][0]['lectures']
            self.assertEqual(lectures[13]['file'], {'key': 'hisob-1-14', 'size': len(PDF)})
            self.assertIsNone(lectures[0]['file']['size'])
            response = client.get(FILE_URL)
            self.assertEqual((response.content, response['Content-Type']), (PDF, 'application/pdf'))
            self.assertIn('no-store', response['Cache-Control'])

    def test_language_and_translation_note(self):
        client = client_for('teacher')
        ru, uz = (client.get(URL, HTTP_X_LANGUAGE=lang).json() for lang in ('ru', 'uz'))
        self.assertEqual(ru[0]['title'], 'Программирование 1, 2')
        self.assertEqual(uz[0]['title'], 'Dasturlash 1, 2')
        self.assertEqual([s['translated'] for s in ru], [True, False])
        self.assertEqual([s['translated'] for s in uz], [False, False])

    def test_only_admin_uploads(self):
        for role, expected in (('student', 403), ('teacher', 403), ('admin', 200)):
            self.assertEqual(client_for(role).put(FILE_URL, upload(), format='multipart').status_code, expected)
        self.assertEqual(CurriculumFile.objects.get().byte_size, len(PDF))

    def test_upload_rejects_bad_input_and_replaces_existing(self):
        admin = client_for('admin')
        self.assertEqual(admin.put(FILE_URL, {}, format='multipart').status_code, 400)
        self.assertEqual(admin.put(FILE_URL, upload(b'<html>'), format='multipart').status_code, 400)
        with patch('apps.curriculum.views.MAX_FILE_BYTES', 5):
            self.assertEqual(admin.put(FILE_URL, upload(), format='multipart').status_code, 400)
        self.assertEqual(admin.put('/api/curriculum/files/nope/', upload(), format='multipart').status_code, 404)
        self.assertFalse(CurriculumFile.objects.exists())
        for data in (PDF, PDF + b' v2'):
            self.assertEqual(admin.put(FILE_URL, upload(data), format='multipart').status_code, 200)
        self.assertEqual(bytes(CurriculumFile.objects.get().data), PDF + b' v2')

    def test_links_only_published_modules(self):
        module = DevelopmentModule.objects.create(
            key='loops-recursion', version=1, cluster=2, title_uz='Sikllar', title_ru='Циклы', content_hash='x')
        client = client_for('student')

        def linked():
            return client.get(URL, HTTP_X_LANGUAGE='uz').json()[0]['semesters'][0]['lectures'][3]['modules']

        with override_settings(DEVELOPMENT_CLUSTER1_ENABLED=True):
            self.assertEqual(linked(), [])
            module.status = 'published'
            module.save()
            self.assertEqual(linked(), [{'key': 'loops-recursion', 'cluster': 2, 'title': 'Sikllar', 'partial': False}])
        with override_settings(DEVELOPMENT_CLUSTER1_ENABLED=False):
            self.assertEqual(linked(), [])


class ImportCommandTests(TestCase):
    def test_stores_known_files_and_refuses_unknown_names(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, 'hisob-1-01.pdf').write_bytes(PDF)
            call_command('import_curriculum_files', folder, verbosity=0)
            self.assertEqual(CurriculumFile.objects.get().key, 'hisob-1-01')
            Path(folder, 'boshqa.pdf').write_bytes(PDF)
            with self.assertRaises(CommandError):
                call_command('import_curriculum_files', folder, verbosity=0)
