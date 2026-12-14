import tempfile
from pathlib import Path
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import StudentProfile, User
from apps.development.models import DevelopmentModule

from .catalogue import FILE_KEYS, SUBJECTS
from .models import CurriculumFile, IndependentTopic, store_file
from .official_topics import OFFICIAL_TOPICS

PDF = b'%PDF-1.4 test'
URL = '/api/curriculum/'
FILE_URL = '/api/curriculum/files/hisob-1-14/'
TOPICS_URL = '/api/curriculum/topics/'
STUDENT_URL = '/api/curriculum/independent/'


def client_for(role):
    user = User.objects.create_user(email=f'{role}@university.edu', password='x', role=role)
    if role == 'student':
        StudentProfile.objects.create(user=user, faculty='F', course='1', group='G', specialization='S', completed_at=timezone.now())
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

    def test_students_get_neither_the_syllabus_nor_a_file(self):
        store_file('hisob-1-14', PDF)
        student = client_for('student')
        self.assertEqual(student.get(URL).status_code, 403)
        self.assertEqual(student.get(FILE_URL).status_code, 403)

    def test_staff_can_read(self):
        store_file('hisob-1-14', PDF)
        for role in ('teacher', 'admin'):
            client = client_for(role)
            lectures = client.get(URL, HTTP_X_LANGUAGE='uz').json()['subjects'][1]['semesters'][0]['lectures']
            self.assertEqual(lectures[13]['file'], {'key': 'hisob-1-14', 'size': len(PDF)})
            self.assertIsNone(lectures[0]['file']['size'])
            response = client.get(FILE_URL)
            self.assertEqual((response.content, response['Content-Type']), (PDF, 'application/pdf'))
            self.assertIn('no-store', response['Cache-Control'])

    def test_language_and_translation_note(self):
        client = client_for('teacher')
        ru, uz = (client.get(URL, HTTP_X_LANGUAGE=lang).json()['subjects'] for lang in ('ru', 'uz'))
        self.assertEqual(ru[0]['title'], 'Программирование 1, 2')
        self.assertEqual(uz[0]['title'], 'Dasturlash 1, 2')
        self.assertEqual([s['translated'] for s in ru], [True, False])
        self.assertEqual([s['translated'] for s in uz], [False, False])

    def test_only_teachers_upload(self):
        for role, expected in (('student', 403), ('admin', 403), ('teacher', 200)):
            self.assertEqual(client_for(role).put(FILE_URL, upload(), format='multipart').status_code, expected)
        self.assertEqual(CurriculumFile.objects.get().byte_size, len(PDF))

    def test_upload_rejects_bad_input_and_replaces_existing(self):
        teacher = client_for('teacher')
        self.assertEqual(teacher.put(FILE_URL, {}, format='multipart').status_code, 400)
        self.assertEqual(teacher.put(FILE_URL, upload(b'<html>'), format='multipart').status_code, 400)
        with patch('apps.curriculum.views.MAX_FILE_BYTES', 5):
            self.assertEqual(teacher.put(FILE_URL, upload(), format='multipart').status_code, 400)
        self.assertEqual(teacher.put('/api/curriculum/files/nope/', upload(), format='multipart').status_code, 404)
        self.assertFalse(CurriculumFile.objects.exists())
        for data in (PDF, PDF + b' v2'):
            self.assertEqual(teacher.put(FILE_URL, upload(data), format='multipart').status_code, 200)
        self.assertEqual(bytes(CurriculumFile.objects.get().data), PDF + b' v2')

    def test_links_only_published_modules(self):
        module = DevelopmentModule.objects.create(
            key='cpp-foundations-control', version=1, cluster=2, title_uz='Sikllar', title_ru='Циклы', content_hash='x')
        client = client_for('teacher')

        def linked():
            return client.get(URL, HTTP_X_LANGUAGE='uz').json()['subjects'][0]['semesters'][0]['lectures'][3]['modules']

        with override_settings(DEVELOPMENT_CLUSTER1_ENABLED=True):
            self.assertEqual(linked(), [])
            module.status = 'published'
            module.save()
            self.assertEqual(linked(), [{'key': 'cpp-foundations-control', 'cluster': 2, 'title': 'Sikllar', 'partial': False}])
        with override_settings(DEVELOPMENT_CLUSTER1_ENABLED=False):
            self.assertEqual(linked(), [])


def publish(key, cluster, **extra):
    return DevelopmentModule.objects.create(key=key, version=1, cluster=cluster, title_uz=key, title_ru=key,
                                            content_hash='x', status='published', **extra)


@override_settings(DEVELOPMENT_CLUSTER1_ENABLED=True)
class IndependentTopicTests(TestCase):
    DATA = {'subject': 'hisob', 'semester': 2, 'title_uz': ' Yangi mavzu ', 'title_ru': '', 'hours': 3, 'module_key': ''}

    def test_official_list_is_loaded_and_adds_up_to_the_syllabus_hours(self):
        self.assertEqual({key: len(rows) for key, rows in OFFICIAL_TOPICS.items()},
                         {('dasturlash', 1): 18, ('dasturlash', 2): 22, ('hisob', 1): 42, ('hisob', 2): 32})
        self.assertEqual(IndependentTopic.objects.count(), 114)
        for subject in SUBJECTS:
            hours = IndependentTopic.objects.filter(subject=subject['key']).values_list('hours', flat=True)
            self.assertEqual(sum(hours), subject['hours']['independent'])
        first = IndependentTopic.objects.filter(subject='hisob', semester=1).first()
        self.assertTrue(first.title_uz.startswith('Sonli ketma-ketliklarni kombinatorika'))

    def test_official_links_point_to_platform_modules(self):
        content = Path(__file__).resolve().parents[1] / 'development/content'
        existing = {path.name.split('.')[0] for path in content.glob('cluster*/*.json')}
        linked = {row[3] for rows in OFFICIAL_TOPICS.values() for row in rows} - {''}
        self.assertEqual(linked - existing, set())

    def test_only_teachers_write(self):
        topic = IndependentTopic.objects.first()
        for role in ('student', 'admin'):
            client = client_for(role)
            self.assertEqual(client.post(TOPICS_URL, self.DATA, format='json').status_code, 403)
            self.assertEqual(client.patch(f'{TOPICS_URL}{topic.pk}/', {'hours': 9}, format='json').status_code, 403)
            self.assertEqual(client.delete(f'{TOPICS_URL}{topic.pk}/').status_code, 403)
        self.assertEqual(APIClient().post(TOPICS_URL, self.DATA, format='json').status_code, 401)
        self.assertEqual(IndependentTopic.objects.count(), 114)

    def test_teacher_adds_edits_and_deletes(self):
        publish('cpp-foundations-control', 2)
        teacher = client_for('teacher')
        created = teacher.post(TOPICS_URL, self.DATA, format='json')
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.json()['title_uz'], 'Yangi mavzu')

        def rows(semester):
            return teacher.get(URL).json()['subjects'][1]['semesters'][semester - 1]['independent_topics']

        self.assertEqual(rows(2)[-1]['id'], created.json()['id'])
        url = f"{TOPICS_URL}{created.json()['id']}/"
        changed = teacher.patch(url, {'semester': 1, 'title_ru': 'Новая тема', 'module_key': 'cpp-foundations-control'}, format='json')
        self.assertEqual(changed.status_code, 200)
        self.assertEqual((rows(1)[-1]['title_ru'], rows(1)[-1]['module_key'], len(rows(2))), ('Новая тема', 'cpp-foundations-control', 32))
        self.assertEqual(teacher.delete(url).status_code, 204)
        self.assertEqual(len(rows(1)), 42)
        self.assertEqual(teacher.delete(url).status_code, 404)

    def test_bad_input_is_explained(self):
        teacher = client_for('teacher')
        bad = ({'title_uz': '  '}, {'title_uz': 'a' * 301}, {'hours': 0}, {'hours': 'x'}, {'semester': 3},
               {'subject': 'fizika'}, {'module_key': 'nope'})
        for change in bad:
            response = teacher.post(TOPICS_URL, {**self.DATA, **change}, format='json', HTTP_X_LANGUAGE='uz')
            self.assertEqual(response.status_code, 400, change)
            self.assertIsInstance(response.json()['detail'], str)
        self.assertEqual(IndependentTopic.objects.count(), 114)

    def test_student_sees_topics_with_their_module_or_cluster(self):
        publish('cpp-foundations-control', 2)
        IndependentTopic.objects.filter(subject='hisob', position=1).update(title_ru='')
        student = client_for('student')
        uz, ru = (student.get(STUDENT_URL, HTTP_X_LANGUAGE=lang).json() for lang in ('uz', 'ru'))
        self.assertEqual(len(uz), 114)
        loops = next(row for row in uz if row['title'].startswith('Takrorlanuvchi'))
        self.assertEqual((loops['module_key'], loops['cluster'], loops['subject'], loops['semester'], loops['hours']),
                         ('cpp-foundations-control', 2, 'Dasturlash 1, 2', 1, 5))
        # Linked to a module that is not published: still listed, under the subject's cluster.
        sequence = next(row for row in uz if row['title'].startswith('Sonli ketma-ketliklarni kombinatorika'))
        self.assertEqual((sequence['module_key'], sequence['cluster']), (None, 1))
        self.assertEqual(ru[[row['id'] for row in uz].index(sequence['id'])]['title'], sequence['title'])

    def test_student_list_is_only_for_students(self):
        self.assertEqual(APIClient().get(STUDENT_URL).status_code, 401)
        self.assertEqual(client_for('teacher').get(STUDENT_URL).status_code, 403)
        with override_settings(DEVELOPMENT_CLUSTER1_ENABLED=False):
            self.assertEqual(client_for('student').get(STUDENT_URL).status_code, 403)

    def test_editing_keeps_a_link_to_a_module_that_was_withdrawn(self):
        topic = IndependentTopic.objects.exclude(module_key='').first()
        response = client_for('teacher').patch(f'{TOPICS_URL}{topic.pk}/', {'hours': 7, 'module_key': topic.module_key}, format='json')
        self.assertEqual((response.status_code, response.json()['hours']), (200, 7))


class ImportCommandTests(TestCase):
    def test_stores_known_files_and_refuses_unknown_names(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, 'hisob-1-01.pdf').write_bytes(PDF)
            call_command('import_curriculum_files', folder, verbosity=0)
            self.assertEqual(CurriculumFile.objects.get().key, 'hisob-1-01')
            Path(folder, 'boshqa.pdf').write_bytes(PDF)
            with self.assertRaises(CommandError):
                call_command('import_curriculum_files', folder, verbosity=0)
