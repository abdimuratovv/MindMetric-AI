from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from .models import User


def _client_for(user):
    client = APIClient()
    client.force_authenticate(user)
    return client


class TeacherRoleTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(email='admin@example.com', password='x', role=User.Role.ADMIN)
        self.teacher = User.objects.create_user(email='teacher@example.com', password='x', role=User.Role.TEACHER)
        self.student = User.objects.create_user(email='student@example.com', password='x', role=User.Role.STUDENT)

    def test_admin_creates_lists_and_deletes_teacher(self):
        client = _client_for(self.admin)
        created = client.post('/api/admin/teachers/', {
            'first_name': 'Ali', 'last_name': 'Karimov', 'email': 'Ali@Uni.uz', 'password': 'secret1',
        }, format='json')
        self.assertEqual(created.status_code, 201)
        teacher = User.objects.get(email='ali@uni.uz')
        self.assertEqual(teacher.role, User.Role.TEACHER)
        self.assertTrue(teacher.check_password('secret1'))

        listed = client.get('/api/admin/teachers/').json()
        self.assertEqual({t['email'] for t in listed}, {'teacher@example.com', 'ali@uni.uz'})

        self.assertEqual(client.delete(f'/api/admin/teachers/{teacher.id}/').status_code, 204)
        self.assertFalse(User.objects.filter(id=teacher.id).exists())

    def test_create_teacher_validation(self):
        client = _client_for(self.admin)
        bad = [
            {'first_name': '', 'last_name': 'K', 'email': 'a@b.uz', 'password': 'secret1'},
            {'first_name': 'A', 'last_name': 'K', 'email': 'not-an-email', 'password': 'secret1'},
            {'first_name': 'A', 'last_name': 'K', 'email': 'teacher@example.com', 'password': 'secret1'},
            {'first_name': 'A', 'last_name': 'K', 'email': 'new@b.uz', 'password': '123'},
        ]
        for payload in bad:
            self.assertEqual(client.post('/api/admin/teachers/', payload, format='json').status_code, 400, payload)

    def test_only_admin_manages_teachers(self):
        for user in (self.teacher, self.student):
            client = _client_for(user)
            self.assertEqual(client.get('/api/admin/teachers/').status_code, 403)
            self.assertEqual(client.delete(f'/api/admin/teachers/{self.teacher.id}/').status_code, 403)

    def test_admin_cannot_delete_non_teacher_through_teacher_endpoint(self):
        client = _client_for(self.admin)
        self.assertEqual(client.delete(f'/api/admin/teachers/{self.student.id}/').status_code, 404)

    def test_teacher_reaches_staff_screens_but_not_admin_only_ones(self):
        teacher = _client_for(self.teacher)
        for url in ('/api/admin/kpis/', '/api/admin/students/', f'/api/admin/students/{self.student.id}/',
                    '/api/teacher/students/', '/api/admin/settings/', '/api/support/threads/', '/api/support/unread/'):
            self.assertEqual(teacher.get(url).status_code, 200, url)
        self.assertEqual(teacher.get('/api/admin/teachers/').status_code, 403)

    def test_teacher_manages_questions(self):
        teacher, student = _client_for(self.teacher), _client_for(self.student)
        payload = {
            'indicator_key': 'math', 'category_ru': 'Т', 'category_uz': 'T', 'question_type': 'single',
            'prompt_ru': '1+1?', 'prompt_uz': '1+1?', 'options_ru': ['1', '2'], 'options_uz': ['1', '2'],
            'correct_indices': [1], 'difficulty': 0.5,
        }
        url = '/api/admin/question-bank/mcq/'
        self.assertEqual(student.get('/api/admin/question-bank/').status_code, 403)
        self.assertEqual(student.post(url, payload, format='json').status_code, 403)
        self.assertEqual(teacher.get('/api/admin/question-bank/').status_code, 200)
        created = teacher.post(url, payload, format='json')
        self.assertEqual(created.status_code, 201, created.content)
        detail = f"{url}{created.json()['id']}/"
        self.assertEqual(student.patch(detail, {'prompt_uz': 'x'}, format='json').status_code, 403)
        self.assertEqual(student.delete(detail).status_code, 403)
        self.assertEqual(teacher.patch(detail, {'prompt_uz': '1 + 1?'}, format='json').status_code, 200)
        self.assertEqual(teacher.delete(detail).status_code, 204)

    def test_teacher_changes_test_settings_but_not_institution(self):
        url, config = '/api/admin/settings/', {'assessmentConfig': {'math': {'questions': 15, 'minutes': 25}}}
        teacher, admin = _client_for(self.teacher), _client_for(self.admin)
        response = teacher.patch(url, config, format='json')
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(response.json()['assessmentConfig']['math'], {'questions': 15, 'minutes': 25})
        for field in ('name', 'academicTerm'):
            self.assertEqual(teacher.patch(url, {field: 'X'}, format='json').status_code, 403)
            self.assertEqual(admin.patch(url, {field: 'X'}, format='json').status_code, 200)
        self.assertEqual(_client_for(self.student).patch(url, config, format='json').status_code, 403)

    def test_student_is_kept_out_of_staff_screens(self):
        student = _client_for(self.student)
        for url in ('/api/admin/kpis/', '/api/admin/students/', '/api/teacher/students/', '/api/admin/settings/'):
            self.assertEqual(student.get(url).status_code, 403, url)

    def test_teacher_logs_in_with_password(self):
        response = APIClient().post('/api/auth/login/', {
            'email': 'teacher@example.com', 'password': 'x', 'role': 'teacher',
        }, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['user']['role'], 'teacher')

    def test_teacher_cannot_use_admin_tab(self):
        response = APIClient().post('/api/auth/login/', {
            'email': 'teacher@example.com', 'password': 'x', 'role': 'admin',
        }, format='json')
        self.assertEqual(response.status_code, 401)

    def test_student_thread_reply_by_teacher_counts_as_staff_answer(self):
        student = _client_for(self.student)
        thread = student.post('/api/support/threads/', {
            'category': 'bug', 'subject': 'Help', 'body': 'Screen is blank',
        }, format='json')
        self.assertEqual(thread.status_code, 201, thread.content)
        thread_id = thread.json()['id']
        reply = _client_for(self.teacher).post(f'/api/support/threads/{thread_id}/messages/', {'body': 'Fixed'}, format='json')
        self.assertIn(reply.status_code, (200, 201), reply.content)
        self.assertEqual(student.get('/api/support/unread/').json()['messages'], 1)


@override_settings(PASSWORDLESS_LOGIN=True)
class PasswordlessLoginTests(TestCase):
    def test_each_role_signs_in_with_empty_fields(self):
        for role in ('student', 'teacher', 'admin'):
            response = APIClient().post('/api/auth/login/', {'email': '', 'password': '', 'role': role}, format='json')
            self.assertEqual(response.status_code, 200, role)
            self.assertEqual(response.json()['user']['role'], role)

    @override_settings(PASSWORDLESS_LOGIN=False)
    def test_disabled_flag_requires_credentials(self):
        response = APIClient().post('/api/auth/login/', {'email': '', 'password': '', 'role': 'teacher'}, format='json')
        self.assertEqual(response.status_code, 400)


class LoginEmailCaseTests(TestCase):
    def _login(self, email, role='teacher'):
        return APIClient().post(
            '/api/auth/login/', {'email': email, 'password': '12345678', 'role': role}, format='json')

    def test_teacher_created_with_capitals_can_type_them_at_login(self):
        admin = APIClient()
        admin.force_authenticate(User.objects.create_user('boss@university.edu', role=User.Role.ADMIN))
        created = admin.post('/api/admin/teachers/', {
            'first_name': 'Gulnur', 'last_name': 'Tleubaeva',
            'email': 'TleubaevaGulnur3839@university.edu', 'password': '12345678',
        }, format='json')
        self.assertEqual(created.status_code, 201)

        for email in ('TleubaevaGulnur3839@university.edu', 'tleubaevagulnur3839@university.edu'):
            self.assertEqual(self._login(email).status_code, 200, email)

    def test_addresses_differing_only_by_case_need_an_exact_match(self):
        first = User.objects.create_user('Same@university.edu', '12345678', role=User.Role.TEACHER)
        User.objects.create_user('same@university.edu', '12345678', role=User.Role.TEACHER)
        self.assertEqual(self._login('Same@university.edu').json()['user']['id'], first.id)
        self.assertEqual(self._login('SAME@university.edu').status_code, 401)


class GulnurTeacherMigrationTests(TestCase):
    EMAIL = 'tleubaevagulnur3839@university.edu'

    def _migrate(self):
        from importlib import import_module

        from django.apps import apps

        import_module('apps.accounts.migrations.0004_gulnur_teacher').make_teacher(apps, None)

    def _login_as_teacher(self):
        return APIClient().post('/api/auth/login/', {
            'email': 'TleubaevaGulnur3839@university.edu', 'password': '12345678', 'role': 'teacher',
        }, format='json')

    def test_student_account_becomes_a_teacher_account(self):
        user = User.objects.create_user(self.EMAIL, 'her-own-password', role=User.Role.STUDENT)
        self._migrate()
        self.assertEqual(self._login_as_teacher().json()['user']['id'], user.id)

    def test_missing_account_is_created(self):
        User.objects.create_user('someone@university.edu', 'x')
        self._migrate()
        self.assertEqual(self._login_as_teacher().status_code, 200)

    def test_existing_teacher_keeps_their_password(self):
        user = User.objects.create_user(self.EMAIL, 'their-own-password', role=User.Role.TEACHER)
        self._migrate()
        user.refresh_from_db()
        self.assertTrue(user.check_password('their-own-password'))

    def test_fresh_database_gets_no_account(self):
        self._migrate()
        self.assertFalse(User.objects.exists())


class SeedDefaultAccountsTests(TestCase):
    def _seed(self):
        import io

        from apps.assessments.management.commands.seed_assessment_content import Command

        Command(stdout=io.StringIO())._seed_default_accounts()

    def _login(self, email, role):
        return APIClient().post(
            '/api/auth/login/', {'email': email, 'password': '12345678', 'role': role}, format='json')

    def test_default_accounts_log_in_with_the_default_password(self):
        self._seed()
        for email, role in (('jordan.blake@university.edu', 'student'),
                            ('elena.marsh@university.edu', 'admin'),
                            ('sam.whitfield@university.edu', 'admin')):
            self.assertEqual(self._login(email, role).status_code, 200, email)

    def test_legacy_demo_emails_are_renamed_once_and_keep_their_data(self):
        old = User.objects.create_user(
            email='demo.student@university.edu', password='demo1234', role=User.Role.STUDENT)
        self._seed()
        old.refresh_from_db()
        self.assertEqual(old.email, 'aziz.karimov@university.edu')
        self.assertEqual(self._login(old.email, 'student').status_code, 200)
        self.assertFalse(User.objects.filter(email__icontains='demo').exists())

        # A redeploy must not overwrite a password the owner changed afterwards.
        old.set_password('changed-by-owner')
        old.save()
        self._seed()
        old.refresh_from_db()
        self.assertTrue(old.check_password('changed-by-owner'))


class SeedTestStudentsCommandTests(TestCase):
    def _run(self, *args):
        import os
        import tempfile
        from unittest import mock

        from django.core.management import call_command

        path = os.path.join(tempfile.mkdtemp(), 'logins.csv')
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop('DATABASE_URL', None)
            call_command('seed_test_students', '--csv', path, *args, stdout=open(os.devnull, 'w'))
        return path

    def test_tops_up_to_total_with_working_logins_and_deletes_only_its_own(self):
        User.objects.create_user(email='real@university.edu', password='x', role=User.Role.STUDENT)
        path = self._run('--total', '30', '--password', 'pw-123456')

        students = User.objects.filter(role=User.Role.STUDENT)
        self.assertEqual(students.count(), 30)
        seeded = students.filter(email__endswith='@talabalar.test')
        self.assertEqual(seeded.count(), 29)
        self.assertFalse(seeded.filter(first_name__icontains='demo').exists())
        self.assertTrue(all(u.student_profile.completed_at for u in seeded))

        with open(path, encoding='utf-8-sig') as handle:
            self.assertEqual(len(handle.read().strip().splitlines()), 30)  # header + 29

        login = APIClient().post('/api/auth/login/', {
            'email': seeded.first().email, 'password': 'pw-123456', 'role': 'student',
        }, format='json')
        self.assertEqual(login.status_code, 200)

        self._run('--total', '30')  # already at target: no-op
        self.assertEqual(User.objects.filter(role=User.Role.STUDENT).count(), 30)

        self._run('--delete')
        self.assertEqual(list(User.objects.filter(role=User.Role.STUDENT).values_list('email', flat=True)), ['real@university.edu'])

    def test_results_are_varied_scored_by_app_and_hidden_from_public_stats(self):
        from apps.assessments.models import AssessmentAttempt
        from apps.scoring import calculators
        from apps.scoring.models import IndicatorScore, OverallScore

        self._run('--total', '120')
        seeded = User.objects.filter(email__endswith='@talabalar.test')
        overall = OverallScore.objects.filter(student__in=seeded)
        self.assertGreater(overall.count(), 60)
        self.assertGreater(len(set(overall.values_list('score', flat=True))), 15)  # not one flat score
        self.assertTrue(AssessmentAttempt.objects.filter(student__in=seeded, status='in_progress').exists())
        self.assertTrue(seeded.filter(attempts__isnull=True).exists())  # some never started

        # Overall score is what the app's own formula gives for those indicator scores.
        sample = overall.first()
        expected = calculators.compute_overall_score(
            IndicatorScore.objects.filter(student=sample.student).values_list('score', flat=True))
        self.assertEqual(sample.score, expected)

        before = OverallScore.objects.count()
        self._run('--total', '120')  # rerun: no new accounts, results untouched
        self.assertEqual(OverallScore.objects.count(), before)

        public = APIClient().get('/api/public/stats/').json()
        self.assertEqual(public[0]['value'], '0')

    def test_refuses_remote_database_without_flag(self):
        import os
        from unittest import mock

        from django.core.management import CommandError, call_command

        with mock.patch.dict(os.environ, {'DATABASE_URL': 'postgresql://x'}):
            with self.assertRaises(CommandError):
                call_command('seed_test_students', '--total', '5')

    def test_repairs_demo_names_without_changing_identity_or_existing_results(self):
        from io import StringIO

        from django.core.management import call_command

        from apps.scoring.models import OverallScore

        first = User.objects.create_user('first@university.edu', first_name='Oʻtkir', last_name='Rahimov')
        second = User.objects.create_user('second@university.edu', first_name="O'tkir", last_name='Rahimov')
        demo = User.objects.create_user('demo@talabalar.test', first_name=' O‘TKIR ', last_name='rahimov')
        other = User.objects.create_user('other@talabalar.test', first_name='', last_name='')
        result = OverallScore.objects.create(student=demo, band='high', score=84)
        output = StringIO()

        call_command('seed_test_students', '--repair-names', stdout=output)
        self.assertIn('demo_names_updated=2', output.getvalue())
        self.assertIn('other_duplicate_name_groups=1', output.getvalue())
        for account in (first, second, demo, other):
            account.refresh_from_db()
        self.assertEqual(first.get_full_name(), 'Oʻtkir Rahimov')
        self.assertEqual(second.get_full_name(), "O'tkir Rahimov")
        self.assertEqual(demo.email, 'demo@talabalar.test')
        self.assertTrue(other.first_name and other.last_name)
        self.assertNotEqual(demo.get_full_name(), other.get_full_name())
        self.assertEqual(OverallScore.objects.get(pk=result.pk).score, 84)

        output = StringIO()
        call_command('seed_test_students', '--repair-names', stdout=output)
        self.assertIn('demo_names_updated=0', output.getvalue())
