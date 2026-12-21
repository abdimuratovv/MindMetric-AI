from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.assessments.models import AssessmentAttempt, CognitiveQuestion, CognitiveResponse
from apps.scoring.models import IndicatorScore, OverallScore
from apps.scoring.state_tracker import StudentStateTracker

from .models import TeacherReview

AUTO = {'position': 1, 'argument_quality': 1, 'counter_argument': 0, 'conclusion': 0}  # 2/10
TEACHER = {'position': 2, 'argument_quality': 3, 'counter_argument': 3, 'conclusion': 2}  # 10/10


def _client_for(user):
    client = APIClient()
    client.force_authenticate(user)
    return client


def _question(key, question_type):
    return CognitiveQuestion.objects.create(
        key=key, category_ru='Логика', category_uz='Mantiq', indicator_key='logic', question_type=question_type,
        prompt_ru=f'Вопрос {key}', prompt_uz=f'Savol {key}',
        correct_indices=[0] if question_type == 'single' else [],
    )


class TeacherStudentListTests(TestCase):
    URL = '/api/teacher/students/'

    def setUp(self):
        self.teacher = User.objects.create_user('lister@example.com', 'x', role=User.Role.TEACHER)

    def _student(self, number, **review):
        student = User.objects.create_user(f's{number}@example.com', role=User.Role.STUDENT)
        if review:
            OverallScore.objects.create(student=student, score=number, band='x')
            TeacherReview.objects.create(student=student, **review)
        return student

    def test_query_count_does_not_grow_with_the_number_of_students(self):
        plain = self._student(1)
        reviewed = self._student(72, submitted=True)
        flagged = self._student(55, flagged=True)
        for number in range(100, 120):
            self._student(number, submitted=False)
        client = _client_for(self.teacher)

        with self.assertNumQueries(2):  # students with scores, then their reviews
            rows = client.get(self.URL).json()

        self.assertEqual([row['id'] for row in rows], sorted(row['id'] for row in rows))
        by_id = {row['id']: row for row in rows}
        self.assertEqual(len(rows), 23)
        self.assertIsNone(by_id[plain.id]['score'])
        self.assertEqual(by_id[reviewed.id]['score'], 72)
        labels = {by_id[s.id]['statusLabel'] for s in (plain, reviewed, flagged)}
        self.assertEqual(len(labels), 3)


class BulkApproveReviewsTests(TestCase):
    URL = '/api/teacher/students/bulk-approve/'

    def test_teacher_affirms_selected_scores_with_one_request(self):
        teacher = User.objects.create_user('reviewer@example.com', role=User.Role.TEACHER)
        first = User.objects.create_user('first@example.com', role=User.Role.STUDENT)
        second = User.objects.create_user('second@example.com', role=User.Role.STUDENT)
        pending = User.objects.create_user('pending@example.com', role=User.Role.STUDENT)
        for student in (first, second):
            OverallScore.objects.create(student=student, score=75, band='developing')
        existing = TeacherReview.objects.create(
            student=first, reviewer=teacher, submitted=True, comment='Tekshirildi',
        )
        client = _client_for(teacher)
        valid = {'student_ids': [first.pk, second.pk], 'approved': True}

        self.assertEqual(client.post(self.URL, {**valid, 'approved': False}, format='json').status_code, 400)
        invalid = {**valid, 'student_ids': [first.pk, second.pk, pending.pk]}
        self.assertEqual(client.post(self.URL, invalid, format='json').status_code, 400)
        self.assertFalse(TeacherReview.objects.filter(approved=True).exists())

        for _ in range(2):
            self.assertEqual(client.post(self.URL, valid, format='json').json(), {'approvedCount': 2})
        existing.refresh_from_db()
        self.assertEqual(existing.comment, 'Tekshirildi')
        self.assertEqual(TeacherReview.objects.filter(reviewer=teacher, approved=True).count(), 2)
        other = User.objects.create_user('other@example.com', role=User.Role.TEACHER)
        self.assertEqual(_client_for(other).post(self.URL, valid, format='json').status_code, 400)


class EssayReviewTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            email='teacher@example.com', password='x', role=User.Role.TEACHER, first_name='Aziza', last_name='K',
        )
        self.student = User.objects.create_user(email='student@example.com', password='x', role=User.Role.STUDENT)
        self.other_student = User.objects.create_user(email='other@example.com', password='x', role=User.Role.STUDENT)

        essay_q = _question('logic-essay-1', CognitiveQuestion.QuestionType.ESSAY)
        mcq_q = _question('logic-mcq-1', CognitiveQuestion.QuestionType.SINGLE)

        self.attempt = AssessmentAttempt.objects.create(student=self.student, assessment_type='logic')
        self.essay = CognitiveResponse.objects.create(
            attempt=self.attempt, question=essay_q, essay_text='Menimcha...', rubric_scores=AUTO, correctness=0.2,
        )
        CognitiveResponse.objects.create(attempt=self.attempt, question=mcq_q, selected_indices=[0], correctness=1.0)
        StudentStateTracker().complete_attempt(self.attempt)  # logic = round(100 * 1.2 / 2) = 60

        self.client = _client_for(self.teacher)
        self.url = f'/api/teacher/students/{self.student.id}/essays/{self.essay.id}/'

    def _logic_score(self):
        return IndicatorScore.objects.get(student=self.student, indicator_key='logic').score

    def test_list_shows_automatic_scores(self):
        self.assertEqual(self._logic_score(), 60)
        self.assertEqual(OverallScore.objects.get(student=self.student).score, 6)
        data = self.client.get(f'/api/teacher/students/{self.student.id}/essays/').json()
        self.assertEqual(len(data['criteria']), 4)
        self.assertEqual(data['indicatorScore'], 60)
        [essay] = data['essays']
        self.assertEqual(essay['autoScores'], AUTO)
        self.assertIsNone(essay['teacherScores'])
        self.assertEqual((essay['autoTotal'], essay['total']), (2, 2))
        self.assertTrue(essay['isCurrentRun'])

    def test_correction_recomputes_indicator_and_overall(self):
        res = self.client.put(self.url, {'rubric_scores': TEACHER, 'comment': ' Yaxshi '}, format='json')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(self._logic_score(), 100)  # (1.0 + 1.0) / 2
        self.assertEqual(OverallScore.objects.get(student=self.student).score, 10)  # 1 of 10 indicators done: 100 x 1/10

        essay = res.json()['essays'][0]
        self.assertEqual(essay['teacherScores'], TEACHER)
        self.assertEqual(essay['autoScores'], AUTO)  # the automatic grade is kept for comparison
        self.assertEqual((essay['autoTotal'], essay['total']), (2, 10))
        self.assertEqual(essay['teacherComment'], 'Yaxshi')
        self.assertEqual(essay['reviewedBy'], 'Aziza K')
        self.assertEqual(res.json()['indicatorScore'], 100)

    def test_withdrawing_correction_restores_automatic_grade(self):
        self.client.put(self.url, {'rubric_scores': TEACHER}, format='json')
        res = self.client.delete(self.url)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(self._logic_score(), 60)
        self.essay.refresh_from_db()
        self.assertIsNone(self.essay.teacher_rubric_scores)
        self.assertIsNone(self.essay.teacher_reviewed_by)
        self.assertAlmostEqual(self.essay.correctness, 0.2)

    def test_invalid_scores_are_rejected(self):
        bad_payloads = [
            {**TEACHER, 'position': 3},           # above the criterion's max
            {**TEACHER, 'conclusion': -1},
            {**TEACHER, 'conclusion': 1.5},
            {**TEACHER, 'conclusion': True},
            {k: v for k, v in TEACHER.items() if k != 'conclusion'},
            {**TEACHER, 'extra': 1},
            'not-an-object',
        ]
        for payload in bad_payloads:
            res = self.client.put(self.url, {'rubric_scores': payload}, format='json')
            self.assertEqual(res.status_code, 400, payload)
        self.assertEqual(self._logic_score(), 60)

    def test_correction_on_an_older_run_leaves_current_scores_alone(self):
        tracker = StudentStateTracker()
        tracker.start_or_restart_attempt(self.student, 'logic')  # retake: cycle 2, essay stays in cycle 1
        self.attempt.refresh_from_db()
        CognitiveResponse.objects.create(
            attempt=self.attempt, question=CognitiveQuestion.objects.get(key='logic-mcq-1'),
            selected_indices=[1], correctness=0.0, cycle=2,
        )
        tracker.complete_attempt(self.attempt)
        self.assertEqual(self._logic_score(), 0)

        res = self.client.put(self.url, {'rubric_scores': TEACHER}, format='json')
        self.assertEqual(res.status_code, 200)
        self.assertFalse(res.json()['essays'][0]['isCurrentRun'])
        self.assertEqual(self._logic_score(), 0)

    def test_cannot_touch_another_students_or_non_essay_answer(self):
        foreign = f'/api/teacher/students/{self.other_student.id}/essays/{self.essay.id}/'
        self.assertEqual(self.client.put(foreign, {'rubric_scores': TEACHER}, format='json').status_code, 404)
        mcq = CognitiveResponse.objects.exclude(id=self.essay.id).get()
        mcq_url = f'/api/teacher/students/{self.student.id}/essays/{mcq.id}/'
        self.assertEqual(self.client.put(mcq_url, {'rubric_scores': TEACHER}, format='json').status_code, 404)

    def test_students_are_kept_out(self):
        client = _client_for(self.student)
        self.assertEqual(client.get(f'/api/teacher/students/{self.student.id}/essays/').status_code, 403)
        self.assertEqual(client.put(self.url, {'rubric_scores': TEACHER}, format='json').status_code, 403)
