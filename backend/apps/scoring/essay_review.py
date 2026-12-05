"""
Teacher correction of automatically graded essay answers.

The automatic grader (essay_grader.py) is a first reader, not the final word: a staff
member can replace its rubric scores for one essay response, or withdraw that
correction to fall back to the automatic grade again. The automatic `rubric_scores`
are kept untouched next to the teacher's, so the two can always be compared.

When the corrected response belongs to the attempt's current, already completed run,
the indicator score, overall score and field recommendation are recomputed straight
away, exactly as if the test had just been submitted with that grade. A correction on
an older run (one the student has since retaken) is stored for the record but doesn't
touch the current scores, which come from the latest run only.

StudentAbilityEstimate.theta is deliberately left alone: it only steers which
question the adaptive engine serves next, and is re-estimated from scratch on the
next run anyway.
"""
from django.db import transaction
from django.utils import timezone

from apps.assessments.models import AssessmentAttempt, CognitiveQuestion, CognitiveResponse

from .essay_grader import ESSAY_RUBRIC_CRITERIA, essay_correctness


class EssayReviewError(ValueError):
    pass


def validate_rubric_scores(raw) -> dict:
    """Exactly the four rubric keys, each a whole number within that criterion's range."""
    if not isinstance(raw, dict):
        raise EssayReviewError('rubric_scores must be an object.')
    expected = {c['key'] for c in ESSAY_RUBRIC_CRITERIA}
    if set(raw) != expected:
        raise EssayReviewError(f'rubric_scores must have exactly these keys: {sorted(expected)}.')
    cleaned = {}
    for criterion in ESSAY_RUBRIC_CRITERIA:
        value = raw[criterion['key']]
        if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= criterion['max_points']:
            raise EssayReviewError(f"{criterion['key']} must be a whole number from 0 to {criterion['max_points']}.")
        cleaned[criterion['key']] = value
    return cleaned


def effective_rubric_scores(response: CognitiveResponse) -> dict:
    return response.teacher_rubric_scores if response.teacher_rubric_scores is not None else response.rubric_scores


def _rescore_if_current(response: CognitiveResponse) -> None:
    from .state_tracker import StudentStateTracker  # state_tracker imports this app's models; avoid a cycle

    attempt = response.attempt
    if (
        attempt.status != AssessmentAttempt.Status.COMPLETED
        or response.cycle != attempt.attempt_cycle
        or attempt.assessment_type not in AssessmentAttempt.MCQ_TYPES
        or attempt.assessment_type in AssessmentAttempt.HYBRID_TYPES
    ):
        return
    tracker = StudentStateTracker()
    tracker._score_mcq(attempt)
    tracker._recompute_overall_score(attempt.student)


def _locked_essay(response_id: int, student) -> CognitiveResponse:
    return (
        CognitiveResponse.objects.select_for_update()
        .select_related('attempt', 'question')
        .get(id=response_id, attempt__student=student, question__question_type=CognitiveQuestion.QuestionType.ESSAY)
    )


def apply_teacher_scores(response_id: int, student, reviewer, rubric_scores, comment: str = '') -> CognitiveResponse:
    scores = validate_rubric_scores(rubric_scores)
    with transaction.atomic():
        response = _locked_essay(response_id, student)
        response.teacher_rubric_scores = scores
        response.teacher_comment = (comment or '').strip()
        response.teacher_reviewed_by = reviewer
        response.teacher_reviewed_at = timezone.now()
        response.correctness = essay_correctness(scores)
        response.save(update_fields=[
            'teacher_rubric_scores', 'teacher_comment', 'teacher_reviewed_by', 'teacher_reviewed_at', 'correctness',
        ])
        _rescore_if_current(response)
    return response


def clear_teacher_scores(response_id: int, student) -> CognitiveResponse:
    with transaction.atomic():
        response = _locked_essay(response_id, student)
        response.teacher_rubric_scores = None
        response.teacher_comment = ''
        response.teacher_reviewed_by = None
        response.teacher_reviewed_at = None
        response.correctness = essay_correctness(response.rubric_scores)
        response.save(update_fields=[
            'teacher_rubric_scores', 'teacher_comment', 'teacher_reviewed_by', 'teacher_reviewed_at', 'correctness',
        ])
        _rescore_if_current(response)
    return response
