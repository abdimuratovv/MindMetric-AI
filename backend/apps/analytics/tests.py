import io

from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.assessments.management.commands.seed_assessment_content import Command
from apps.reviews.models import TeacherReview
from apps.scoring.models import OverallScore


class LandingStatsTests(TestCase):
    def setUp(self):
        seed = Command(stdout=io.StringIO())
        seed._seed_roster(seed._seed_default_accounts())

    def _assess(self, email):
        student, _ = User.objects.get_or_create(email=email, defaults={'role': User.Role.STUDENT})
        OverallScore.objects.update_or_create(student=student, defaults={'score': 70, 'band': 'x'})
        return student

    def _values(self):
        return [tile['value'] for tile in APIClient().get('/api/public/stats/').json()]

    def test_sample_accounts_are_not_counted(self):
        # The six seeded roster students have scores and two reviews already.
        for email in ('jordan.blake@university.edu', 'student@mindmetric.local', 'x@talabalar.test'):
            self._assess(email)

        self.assertEqual(self._values(), ['0', '0%', '10'])

    def test_real_students_are_counted(self):
        reviewed = self._assess('first@university.edu')
        other = self._assess('second@university.edu')
        unscored = User.objects.create_user('third@university.edu', role=User.Role.STUDENT)
        teacher = User.objects.create_user('teacher@university.edu', role=User.Role.TEACHER)
        admin = User.objects.create_user('admin@university.edu', role=User.Role.ADMIN)
        TeacherReview.objects.create(student=other, reviewer=teacher, submitted=True)
        client = APIClient()
        url = f'/api/teacher/students/{reviewed.pk}/review/'

        client.force_authenticate(admin)
        self.assertEqual(client.post(url, {'approved': True}, format='json').status_code, 403)
        client.force_authenticate(teacher)
        self.assertEqual(client.post(url, {'approved': 'false'}, format='json').status_code, 400)
        unscored_url = f'/api/teacher/students/{unscored.pk}/review/'
        self.assertEqual(client.post(unscored_url, {'approved': True}, format='json').status_code, 400)
        self.assertEqual(self._values(), ['2', '0%', '10'])

        self.assertEqual(client.post(url, {'approved': True}, format='json').status_code, 200)
        self.assertEqual(self._values(), ['2', '50%', '10'])
