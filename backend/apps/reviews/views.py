from django.db import transaction
from django.db.models import Exists, OuterRef, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.accounts.permissions import IsStaffMember, IsTeacher
from apps.analytics.public_stats import public_students
from apps.assessments.models import CognitiveQuestion, CognitiveResponse
from apps.i18n import get_language
from apps.scoring.constants import INDICATOR_CHOICES, INDICATOR_SHORT_LABELS
from apps.scoring.essay_grader import ESSAY_MAX_TOTAL_POINTS, ESSAY_RUBRIC_CRITERIA
from apps.scoring.essay_review import (
    EssayReviewError, apply_teacher_scores, clear_teacher_scores, effective_rubric_scores,
)
from apps.scoring.models import FieldRecommendation, IndicatorScore, OverallScore
from apps.scoring.views import serialize_field_recommendation

from .models import RUBRIC_ITEMS, TeacherReview
from .status import status_style


class TeacherStudentListView(APIView):
    """
    GET /api/teacher/students/?search=&faculty=&course=&group=

    Feeds {{ teacherStudents }} — searchable by name/program, same `.filter()`
    semantics as the mockup's client-side search over `STUDENTS`, now a
    server-side query so the roster isn't hardcoded. faculty/course/group
    narrow it further using the student's onboarding-survey answers
    (accounts.StudentProfile) — options come from
    GET /api/admin/student-filter-options/.
    """

    permission_classes = [IsStaffMember]

    def get(self, request):
        lang = get_language(request)
        search = request.query_params.get('search', '')
        students = User.objects.filter(role=User.Role.STUDENT)
        if search:
            students = students.filter(
                Q(first_name__icontains=search) | Q(last_name__icontains=search) | Q(program__icontains=search)
            )
        faculty = request.query_params.get('faculty', '')
        if faculty:
            students = students.filter(student_profile__faculty=faculty)
        course = request.query_params.get('course', '')
        if course:
            students = students.filter(student_profile__course=course)
        group = request.query_params.get('group', '')
        if group:
            students = students.filter(student_profile__group=group)

        # Scores are joined and reviews fetched in one go: a query per student
        # made this screen take longer with every account.
        students = students.annotate(
            is_public_student=Exists(public_students().filter(pk=OuterRef('pk'))),
        ).select_related('overall_score').prefetch_related('reviews_received').order_by('id')

        rows = []
        for student in students:
            overall = getattr(student, 'overall_score', None)
            review = next(iter(student.reviews_received.all()), None)  # at most one per student
            status = review.status if review else 'pending'
            style = status_style(status, lang)
            rows.append({
                'id': student.id,
                'name': student.get_full_name() or student.email,
                'program': student.program,
                'initials': student.initials,
                'score': overall.score if overall else None,
                'canBulkApprove': bool(
                    request.user.role == User.Role.TEACHER
                    and student.is_public_student and overall
                    and not (review and review.submitted and (
                        review.approved or review.reviewer_id != request.user.pk
                    ))
                ),
                'statusLabel': style['label'], 'statusBg': style['bg'], 'statusColor': style['color'],
            })
        return Response(rows)


class TeacherStudentDetailView(APIView):
    """
    GET /api/teacher/students/{id}/

    Feeds `selectedStudent` (profile + score) and `{{ selectedStudent.indicatorTags }}`
    (all 10 indicators, not just the ones the student has completed — a student can reach
    a teacher review after finishing just one assessment, same as the results screens; see
    apps.scoring.views.ResultsSummaryView's docstring. Each tag carries `completed` so the
    reviewer can tell "not scored" apart from a genuine low score).
    """

    permission_classes = [IsStaffMember]

    def get(self, request, student_id):
        lang = get_language(request)
        student = get_object_or_404(User, id=student_id, role=User.Role.STUDENT)
        overall = OverallScore.objects.filter(student=student).first()
        scores_by_key = {
            row.indicator_key: row.score
            for row in IndicatorScore.objects.filter(student=student)
        }
        field_recommendation = FieldRecommendation.objects.filter(student=student).first()

        return Response({
            'id': student.id,
            'name': student.get_full_name() or student.email,
            'program': student.program,
            'score': overall.score if overall else None,
            'programmingAptitudeScore': overall.programming_aptitude_score if overall else None,
            'fieldRecommendations': serialize_field_recommendation(field_recommendation, lang),
            'indicatorTags': [
                {
                    'label': INDICATOR_SHORT_LABELS[lang][key],
                    'score': scores_by_key.get(key),
                    'completed': key in scores_by_key,
                }
                for key, _ in INDICATOR_CHOICES
            ],
            'rubricLabels': [{'key': item['key'], 'label': item[lang]} for item in RUBRIC_ITEMS],
        })


class SubmitReviewView(APIView):
    """Submit a review, optionally with the teacher's explicit approval of the assessment."""

    permission_classes = [IsStaffMember]

    @transaction.atomic
    def post(self, request, student_id):
        student = get_object_or_404(User.objects.select_for_update(), id=student_id, role=User.Role.STUDENT)
        approved = request.data.get('approved', False)
        if not isinstance(approved, bool):
            raise ValidationError({'approved': 'Expected a boolean.'})
        if approved:
            if request.user.role != User.Role.TEACHER:
                raise PermissionDenied()
            if not OverallScore.objects.filter(student=student).exists():
                raise ValidationError({'approved': 'An assessment result is required before approval.'})
        TeacherReview.objects.update_or_create(
            student=student,
            defaults={
                'reviewer': request.user,
                'rubric_scores': request.data.get('rubric_scores', {}),
                'comment': request.data.get('comment', ''),
                'submitted': True,
                'submitted_at': timezone.now(),
                'approved': approved,
            },
        )
        return Response({'reviewSubmitted': True})


class BulkApproveReviewsView(APIView):
    permission_classes = [IsTeacher]

    @transaction.atomic
    def post(self, request):
        if request.data.get('approved') is not True:
            raise ValidationError({'approved': 'Explicit teacher approval is required.'})
        student_ids = set(serializers.ListField(
            child=serializers.IntegerField(min_value=1), allow_empty=False, max_length=1000,
        ).run_validation(request.data.get('student_ids')))
        students = list(public_students().select_for_update().filter(
            pk__in=student_ids, overall_score__isnull=False,
        ).order_by('pk').values_list('pk', flat=True))
        if len(students) != len(student_ids):
            raise ValidationError({'student_ids': 'Each student must have an assessment result.'})

        reviews = {review.student_id: review for review in TeacherReview.objects.filter(student_id__in=students)}
        if any(review.submitted and review.reviewer_id != request.user.pk for review in reviews.values()):
            raise ValidationError({'student_ids': 'A selected student has a review from another reviewer.'})

        now = timezone.now()
        new_reviews = [
            TeacherReview(student_id=student_id, reviewer=request.user, approved=True, submitted=True, submitted_at=now)
            for student_id in students if student_id not in reviews
        ]
        TeacherReview.objects.bulk_create(new_reviews)
        TeacherReview.objects.filter(student_id__in=reviews, submitted=False).update(
            reviewer=request.user, submitted=True, submitted_at=now, approved=True,
        )
        TeacherReview.objects.filter(student_id__in=reviews, submitted=True, approved=False).update(
            approved=True, submitted_at=now,
        )
        return Response({'approvedCount': len(students)})


def _serialize_essay(response: CognitiveResponse, lang: str) -> dict:
    attempt = response.attempt
    reviewer = response.teacher_reviewed_by
    effective = effective_rubric_scores(response)
    return {
        'id': response.id,
        'prompt': getattr(response.question, f'prompt_{lang}'),
        'text': response.essay_text,
        'respondedAt': response.responded_at,
        # Only the latest run of the test feeds the student's current scores — a
        # correction on an older run is kept for the record but changes nothing.
        'isCurrentRun': response.cycle == attempt.attempt_cycle,
        'autoScores': response.rubric_scores,
        'teacherScores': response.teacher_rubric_scores,
        'teacherComment': response.teacher_comment,
        'reviewedBy': (reviewer.get_full_name() or reviewer.email) if reviewer else None,
        'reviewedAt': response.teacher_reviewed_at,
        'autoTotal': sum(response.rubric_scores.values()),
        'total': sum(effective.values()),
    }


def _essay_payload(student, lang: str) -> dict:
    responses = (
        CognitiveResponse.objects
        .filter(attempt__student=student, question__question_type=CognitiveQuestion.QuestionType.ESSAY)
        .select_related('attempt', 'question', 'teacher_reviewed_by')
        .order_by('-cycle', 'responded_at')
    )
    indicator_key = 'logic'
    indicator = IndicatorScore.objects.filter(student=student, indicator_key=indicator_key).first()
    overall = OverallScore.objects.filter(student=student).first()
    return {
        'criteria': [
            {'key': c['key'], 'label': c[lang], 'maxPoints': c['max_points']} for c in ESSAY_RUBRIC_CRITERIA
        ],
        'maxTotal': ESSAY_MAX_TOTAL_POINTS,
        'indicatorLabel': INDICATOR_SHORT_LABELS[lang][indicator_key],
        'indicatorScore': indicator.score if indicator else None,
        'overallScore': overall.score if overall else None,
        'essays': [_serialize_essay(r, lang) for r in responses],
    }


class TeacherEssayListView(APIView):
    """
    GET /api/teacher/students/{id}/essays/

    Every automatically graded essay answer of this student (newest run first), with
    the automatic rubric scores and any teacher correction side by side.
    """

    permission_classes = [IsStaffMember]

    def get(self, request, student_id):
        student = get_object_or_404(User, id=student_id, role=User.Role.STUDENT)
        return Response(_essay_payload(student, get_language(request)))


class TeacherEssayReviewView(APIView):
    """
    PUT    /api/teacher/students/{id}/essays/{response_id}/ {rubric_scores, comment}
           — replace the automatic grade with the teacher's.
    DELETE /api/teacher/students/{id}/essays/{response_id}/
           — withdraw the correction; the automatic grade applies again.

    Both recompute the student's scores (see apps.scoring.essay_review) and answer with
    the same payload as the list view, so the screen can redraw in one round trip.
    """

    permission_classes = [IsStaffMember]

    def put(self, request, student_id, response_id):
        student = get_object_or_404(User, id=student_id, role=User.Role.STUDENT)
        try:
            apply_teacher_scores(
                response_id, student, request.user,
                request.data.get('rubric_scores'), request.data.get('comment', ''),
            )
        except CognitiveResponse.DoesNotExist:
            return Response({'detail': 'Essay answer not found.'}, status=404)
        except EssayReviewError as exc:
            return Response({'detail': str(exc)}, status=400)
        return Response(_essay_payload(student, get_language(request)))

    def delete(self, request, student_id, response_id):
        student = get_object_or_404(User, id=student_id, role=User.Role.STUDENT)
        try:
            clear_teacher_scores(response_id, student)
        except CognitiveResponse.DoesNotExist:
            return Response({'detail': 'Essay answer not found.'}, status=404)
        return Response(_essay_payload(student, get_language(request)))
