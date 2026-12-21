import io

from django.core.management import call_command
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.assessments.models import AssessmentAttempt
from apps.reviews.models import TeacherReview
from apps.scoring.models import IndicatorScore, OverallScore


def _student(email):
    return User.objects.create_user(email, role=User.Role.STUDENT)


def _fill():
    call_command('fill_demo_results', stdout=io.StringIO())


@override_settings(LANDING_DEMO_DATA=True)
class DemoResultsTests(TestCase):
    def setUp(self):
        self.real = _student('real@university.edu')
        self.testers = [_student(f't{n}@talabalar.test') for n in range(49)]
        real_scored = _student('scored@university.edu')
        OverallScore.objects.create(student=real_scored, score=70, band='x')
        self.busy = self.testers[0]
        AssessmentAttempt.objects.create(student=self.busy, assessment_type='logic', status='in_progress')

    def test_fills_only_test_accounts_and_reviews_84_percent(self):
        _fill()

        self.assertEqual(OverallScore.objects.count(), 50)  # 49 test accounts + the real scored one
        self.assertFalse(OverallScore.objects.filter(student=self.real).exists())
        reviews = TeacherReview.objects.filter(submitted=True)
        self.assertEqual(reviews.count(), 42)  # 84% of 50
        for review in reviews:
            self.assertTrue(review.student.email.endswith('@talabalar.test'))
            self.assertIsNone(review.reviewer)  # never attributed to a real teacher
            self.assertIn('Namoyish', review.comment)
        # A test someone has open is left as it is, and gets no made-up score.
        self.assertEqual(AssessmentAttempt.objects.get(student=self.busy, assessment_type='logic').status, 'in_progress')
        self.assertFalse(IndicatorScore.objects.filter(student=self.busy, indicator_key='logic').exists())

        _fill()
        self.assertEqual(TeacherReview.objects.count(), 42)

    @override_settings(LANDING_DEMO_DATA=False)
    def test_switched_off_creates_nothing(self):
        _fill()
        self.assertEqual(OverallScore.objects.count(), 1)
        self.assertFalse(TeacherReview.objects.exists())

    def test_landing_shows_demo_numbers_only_with_a_notice(self):
        _fill()
        client = APIClient()

        shown = client.get('/api/public/stats/?notice=1', HTTP_X_LANGUAGE='uz').json()
        self.assertEqual([shown[0]['value'], shown[1]['value']], ['50', '84%'])
        self.assertTrue(all('Namoyish' in row['notice'] for row in shown))

        # A page that cannot display the notice gets the real numbers.
        plain = client.get('/api/public/stats/').json()
        self.assertEqual([plain[0]['value'], plain[1]['value']], ['1', '0%'])
        self.assertNotIn('notice', plain[0])

        with override_settings(LANDING_DEMO_DATA=False):
            off = client.get('/api/public/stats/?notice=1').json()
        self.assertEqual(off[0]['value'], '1')
        self.assertNotIn('notice', off[0])
