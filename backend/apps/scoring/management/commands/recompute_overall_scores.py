"""
Recomputes OverallScore (and the field recommendation alongside it) for every
student with at least one IndicatorScore, using the current calculators.py
logic. Stored scores otherwise only refresh on a student's next answer, so
this runs on every Render build (idempotent) to keep them in step with any
formula change.

Usage:
    python manage.py recompute_overall_scores
"""
import os
from secrets import token_urlsafe

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db.models import Exists, OuterRef

from apps.accounts.models import TEST_EMAIL_DOMAIN
from apps.analytics.public_stats import public_assessment_totals, public_students
from apps.assessments.models import AssessmentAttempt
from apps.scoring.models import IndicatorScore
from apps.scoring.state_tracker import StudentStateTracker

User = get_user_model()


class Command(BaseCommand):
    help = "Recompute OverallScore/FieldRecommendation for every student with IndicatorScore rows."

    def handle(self, *args, **options):
        student_ids = IndicatorScore.objects.values_list('student_id', flat=True).distinct()
        tracker = StudentStateTracker()
        count = 0
        for student in User.objects.filter(id__in=student_ids):
            tracker._recompute_overall_score(student)
            count += 1
        self.stdout.write(self.style.SUCCESS(f'Recomputed overall score for {count} student(s).'))
        students = public_students()
        totals = public_assessment_totals(students)
        completed_unscored = students.filter(
            Exists(AssessmentAttempt.objects.filter(
                student_id=OuterRef('pk'), status=AssessmentAttempt.Status.COMPLETED,
            )),
            overall_score__isnull=True,
        ).count()
        self.stdout.write(
            f'Assessment audit: students={students.count()}, assessed={totals["assessed"]}, '
            f'completed_unscored={completed_unscored}, teacher_reviews={totals["reviewed"]}, '
            f'teacher_approvals={totals["approved"]}.'
        )
        if (
            os.environ.get('RENDER') == 'true'
            and os.environ.get('IS_PULL_REQUEST') != 'true'
            and os.environ.get('MINDMETRIC_DEMO_STUDENT_TARGET')
        ):
            self._seed_requested_demo_cohort()

    def _seed_requested_demo_cohort(self):
        from apps.accounts.demo_assessments import REVIEWER_EMAIL

        try:
            target = int(os.environ['MINDMETRIC_DEMO_STUDENT_TARGET'])
        except ValueError as error:
            raise CommandError('MINDMETRIC_DEMO_STUDENT_TARGET must be a positive integer.') from error
        if target < 1:
            raise CommandError('MINDMETRIC_DEMO_STUDENT_TARGET must be a positive integer.')
        demos = User.objects.filter(role=User.Role.STUDENT, email__iendswith=f'@{TEST_EMAIL_DOMAIN}')
        completed_fixtures = demos.filter(
            reviews_received__reviewer__email=REVIEWER_EMAIL,
            reviews_received__approved=True,
            reviews_received__submitted=True,
        ).count()
        if completed_fixtures >= max(demos.count(), target):
            self.stdout.write(f'Demo cohort already provisioned: {completed_fixtures} test accounts.')
            return
        call_command(
            'seed_test_students', '--demo-total', str(target), '--allow-remote', '--skip-csv',
            password=token_urlsafe(32), stdout=self.stdout,
        )
