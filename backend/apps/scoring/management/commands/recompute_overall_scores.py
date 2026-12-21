"""
Recomputes OverallScore (and the field recommendation alongside it) for every
student with at least one IndicatorScore, using the current calculators.py
logic. Stored scores otherwise only refresh on a student's next answer, so
this runs on every Render build (idempotent) to keep them in step with any
formula change.

Usage:
    python manage.py recompute_overall_scores
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db.models import Exists, OuterRef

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
