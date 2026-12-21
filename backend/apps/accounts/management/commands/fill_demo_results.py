"""
Demo data for presentations (settings.LANDING_DEMO_DATA): every test account
(TEST_EMAIL_DOMAIN) gets sample results, and sample teacher reviews are added
until DEMO_REVIEWED_PERCENT of all assessed students count as reviewed.

Real accounts never get a made-up score or review, and no sample review is put
in a real teacher's name. The landing page labels these numbers as demo data.
`seed_test_students --delete` removes all of it. Safe to run repeatedly.
"""
import random
from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import TEST_EMAIL_DOMAIN, User
from apps.assessments.models import AssessmentAttempt
from apps.reviews.models import RUBRIC_ITEMS, TeacherReview
from apps.scoring.models import IndicatorScore, OverallScore
from apps.scoring.state_tracker import StudentStateTracker

DEMO_REVIEWED_PERCENT = 84
DEMO_REVIEW_COMMENT = 'Namoyish ma’lumoti — haqiqiy tekshiruv emas. / Демонстрационные данные — не настоящая проверка.'


class Command(BaseCommand):
    help = 'Give test accounts sample results and reviews for a labelled demo.'

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.LANDING_DEMO_DATA:
            return
        rng = random.Random(2026)
        testers = User.objects.filter(role=User.Role.STUDENT, email__endswith=f'@{TEST_EMAIL_DOMAIN}')
        scored = self._score(list(testers.filter(overall_score__isnull=True).order_by('id')), rng)
        reviewed = self._review(testers, rng)
        self.stdout.write(f'  demo data: {scored} test accounts scored, {reviewed} sample reviews')

    def _score(self, students, rng):
        now = timezone.now()
        # A test someone has open on a test account is theirs: leave it unscored.
        taken = set(AssessmentAttempt.objects.filter(student__in=students).values_list('student_id', 'assessment_type'))
        attempts, scores = [], []
        for student in students:
            ability = min(max(rng.gauss(62, 13), 20), 95)
            for key, _ in AssessmentAttempt.Type.choices:
                if (student.id, key) in taken:
                    continue
                completed_at = now - timedelta(days=rng.randint(1, 60), minutes=rng.randint(0, 1440))
                attempts.append(AssessmentAttempt(
                    student=student, assessment_type=key, status=AssessmentAttempt.Status.COMPLETED,
                    started_at=completed_at - timedelta(minutes=rng.randint(8, 40)), completed_at=completed_at,
                ))
                score = round(min(max(rng.gauss(ability, 11), 3), 100))
                scores.append(IndicatorScore(student=student, indicator_key=key, score=score))
        AssessmentAttempt.objects.bulk_create(attempts, batch_size=500)
        IndicatorScore.objects.bulk_create(scores, batch_size=500, ignore_conflicts=True)
        tracker = StudentStateTracker()
        for student in students:
            tracker._recompute_overall_score(student)
        return len(students)

    def _review(self, testers, rng):
        assessed = OverallScore.objects.count()
        done = TeacherReview.objects.filter(submitted=True, student__overall_score__isnull=False).count()
        needed = max(round(assessed * DEMO_REVIEWED_PERCENT / 100) - done, 0)
        waiting = testers.filter(overall_score__isnull=False, reviews_received__isnull=True).order_by('id')
        now = timezone.now()
        reviews = [
            TeacherReview(
                student=student, submitted=True, submitted_at=now - timedelta(days=rng.randint(0, 20)),
                rubric_scores={item['key']: rng.randint(3, 5) for item in RUBRIC_ITEMS},
                comment=DEMO_REVIEW_COMMENT,
            )
            for student in waiting[:needed]
        ]
        TeacherReview.objects.bulk_create(reviews, batch_size=500)
        return len(reviews)
