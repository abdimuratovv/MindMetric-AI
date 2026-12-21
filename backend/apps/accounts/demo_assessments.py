"""Completed assessment fixtures for the reserved load-test accounts."""
from collections import defaultdict
from datetime import timedelta

from django.core.management.base import CommandError
from django.utils import timezone

from apps.accounts.models import TEST_EMAIL_DOMAIN, User
from apps.assessments import limits
from apps.assessments.coding_sandbox import run_test_cases
from apps.assessments.models import (
    AnagramItem, AnagramResponse, AssessmentAttempt, CodingProblem, CodingSubmission, CognitiveQuestion,
    CognitiveResponse, LearningModule, LearningResponse, SjtResponse, SjtScenario,
)
from apps.assessments.views import ANAGRAM_SLOTS, LEARNING_FAMILY_ORDER
from apps.i18n import DEFAULT_LANGUAGE
from apps.reviews.models import RUBRIC_ITEMS, TeacherReview
from apps.scoring import calculators
from apps.scoring.essay_grader import essay_correctness, grade_essay_response
from apps.scoring.models import FieldRecommendation, IndicatorScore, OverallScore
from apps.scoring.state_tracker import ANAGRAM_EFFORT_TARGET_MS, StudentStateTracker, sjt_points

FIXTURE_VERSION = 2
REVIEWER_EMAIL = f'fixture-reviewer@{TEST_EMAIL_DOMAIN}'
REVIEW_COMMENT = 'Demo yuklama sinovi / Синтетическая проверка для нагрузочного теста'
DEMO_ESSAY = (
    "Menimcha, bu demo mashqda muammoni bir nechta nuqtai nazardan ko‘rib chiqish foydali. "
    "Birinchidan, dalillarni solishtirish kerak. Ikkinchidan, masalan, natijani boshqa holatda ham "
    "tekshirish mumkin. Biroq har bir holatdagi shartlar farq qiladi, ammo umumiy mezonlar saqlanadi. "
    "Xulosa qilib aytganda, yechim dalillarga tayanishi kerak."
)
CODING_FIXTURE_PREFIX = 'demo-load-coding-'


def _demo_coding_pool(count):
    specs = []
    for index in range(1, count + 1):
        factor, offset = (index - 1) // 10 + 2, index % 10
        specs.append(CodingProblem(
            slug=f'{CODING_FIXTURE_PREFIX}{index}',
            title_uz=f'Demo hisoblash {index}', title_ru=f'Демо-вычисление {index}',
            statement_uz=f'n sonini {factor} ga ko‘paytiring va {offset} ni qo‘shing.',
            statement_ru=f'Умножьте число n на {factor} и прибавьте {offset}.',
            example_uz=f'2 → {2 * factor + offset}', example_ru=f'2 → {2 * factor + offset}',
            starter_code_uz='function calculate(n) {}', starter_code_ru='function calculate(n) {}',
            function_name='calculate', target_time_seconds=240, is_active=False,
            test_cases=[
                {'input': value, 'expected': value * factor + offset, 'hidden': case > 0, 'label': f'Test {case + 1}'}
                for case, value in enumerate((2, -5, 0, 17))
            ],
        ))
    CodingProblem.objects.bulk_create(specs, ignore_conflicts=True)
    problems = {
        problem.slug: problem for problem in CodingProblem.objects.filter(slug__in=[spec.slug for spec in specs])
    }
    solutions = []
    for index, spec in enumerate(specs, 1):
        problem = problems[spec.slug]
        if problem.is_active or problem.test_cases != spec.test_cases:
            raise CommandError(f'Coding fixture {spec.slug} conflicts with an existing problem.')
        factor, offset = (index - 1) // 10 + 2, index % 10
        code = f'function calculate(n) {{ return n * {factor} + {offset}; }}'
        results = run_test_cases(problem.function_name, code, problem.test_cases)
        if not results or not all(result['passed'] for result in results):
            raise CommandError(f'Demo coding solution failed checks for {spec.slug}.')
        solutions.append((problem, code, results))
    return solutions


def _pick(rng, pool, limit):
    return rng.sample(pool, min(limit, len(pool)))


class DemoAssessments:
    def __init__(self, rng):
        self.rng = rng
        self.config = limits.get_all_config()
        self.mcq = defaultdict(list)
        for question in CognitiveQuestion.objects.order_by('pk'):
            self.mcq[question.indicator_key].append(question)
        self.scenarios = list(SjtScenario.objects.filter(is_active=True).order_by('pk'))
        self.modules = defaultdict(list)
        for module in LearningModule.objects.filter(is_active=True).prefetch_related('items').order_by('pk'):
            if {item.block for item in module.items.all()} == {1, 2, 3}:
                self.modules[module.family].append(module)
        self.anagrams = defaultdict(list)
        for item in AnagramItem.objects.filter(is_active=True, language='uz').order_by('pk'):
            self.anagrams[item.difficulty].append(item)
        if (
            not all(self.mcq[key] for key in AssessmentAttempt.MCQ_TYPES)
            or not self.scenarios
            or not all(self.modules[family] for family in LEARNING_FAMILY_ORDER)
            or not all(len(self.anagrams[difficulty]) >= ANAGRAM_SLOTS.count(difficulty) for difficulty in ANAGRAM_SLOTS)
        ):
            raise CommandError('Assessment content is incomplete. Run seed_assessment_content first.')
        self.solutions = _demo_coding_pool(self.config['algorithmic']['codingTasks'])

    def prepare(self, attempt, ability):
        key = attempt.assessment_type
        plan = dict(self.config.get(key, {}), demo_fixture=FIXTURE_VERSION)
        attempt.config_snapshot = plan
        if key in AssessmentAttempt.MCQ_TYPES:
            responses = self._mcq_responses(attempt, ability)
            score = StudentStateTracker.mcq_score(responses)
            if key in AssessmentAttempt.HYBRID_TYPES:
                coding = self._coding_submissions(attempt, ability)
                plan['codingTasks'] = len(coding)
                attempt.mcq_phase_score = score
                attempt.coding_started_at = attempt.started_at + timedelta(minutes=2)
                return responses + coding, StudentStateTracker.hybrid_score(score, coding)
            return responses, score
        if key in AssessmentAttempt.SJT_TYPES:
            responses = self._sjt_responses(attempt, ability)
            return responses, StudentStateTracker.sjt_score([response.points for response in responses])
        if key in AssessmentAttempt.ANAGRAM_TYPES:
            responses = self._anagram_responses(attempt, ability)
            return responses, StudentStateTracker.anagram_score(responses)
        responses = self._learning_responses(attempt, ability)
        return responses, StudentStateTracker.learning_score(responses)

    def _mcq_responses(self, attempt, ability):
        key = attempt.assessment_type
        questions = _pick(self.rng, self.mcq[key], self.config[key]['questions'])
        correct_positions = set(self.rng.sample(range(len(questions)), round(ability * len(questions))))
        responses = []
        for position, question in enumerate(questions):
            response = CognitiveResponse(
                attempt=attempt, question=question, cycle=attempt.attempt_cycle,
                response_time_ms=self.rng.randint(8_000, 28_000),
            )
            correct = position in correct_positions
            if question.question_type == CognitiveQuestion.QuestionType.ESSAY:
                response.essay_text = DEMO_ESSAY if correct else "Demo javob. Mavzuga qisqa izoh."
                response.rubric_scores = grade_essay_response(response.essay_text)
                response.correctness = essay_correctness(response.rubric_scores)
            else:
                indices = question.correct_indices
                options = [i for i in range(len(question.options_uz)) if i not in indices]
                response.selected_indices = indices if correct else (
                    [self.rng.choice(options)] if options else indices[:-1]
                )
                response.correctness = float(sorted(response.selected_indices) == sorted(indices))
            responses.append(response)
        return responses

    def _coding_submissions(self, attempt, ability):
        return [
            CodingSubmission(
                attempt=attempt, cycle=attempt.attempt_cycle, problem=problem, code=code, is_final=True,
                test_results=results, passed_count=len(results), total_count=len(results),
                elapsed_ms=round(problem.target_time_seconds * (2.7 - 1.8 * ability) * 1000),
            )
            for problem, code, results in _pick(self.rng, self.solutions, self.config['algorithmic']['codingTasks'])
        ]

    def _sjt_responses(self, attempt, ability):
        responses = []
        for scenario in _pick(self.rng, self.scenarios, self.config['teamwork']['questions']):
            best = scenario.ratings.index(4 if self.rng.random() < ability else 3)
            worst = scenario.ratings.index(1 if self.rng.random() < ability else 2)
            responses.append(SjtResponse(
                attempt=attempt, scenario=scenario, cycle=attempt.attempt_cycle, best_index=best, worst_index=worst,
                points=sjt_points(scenario.ratings, best, worst), response_time_ms=self.rng.randint(15_000, 42_000),
            ))
        return responses

    def _anagram_responses(self, attempt, ability):
        pools = {difficulty: self.rng.sample(items, len(items)) for difficulty, items in self.anagrams.items()}
        items = [pools[difficulty].pop() for difficulty in ANAGRAM_SLOTS]
        attempt.anagram_plan = {'cycle': attempt.attempt_cycle, 'items': [item.pk for item in items]}
        responses = []
        for item in items:
            solved = bool(item.answers and (item.difficulty != 'hard' or self.rng.random() < ability))
            guesses = []
            if not solved:
                for _ in range(20):
                    guess = ''.join(self.rng.sample(item.letters, len(item.letters)))
                    if guess not in item.answers and guess not in guesses:
                        guesses.append(guess)
                    if len(guesses) == 5:
                        break
            responses.append(AnagramResponse(
                attempt=attempt, item=item, cycle=attempt.attempt_cycle, solved=solved, skipped=not solved,
                guesses=guesses, active_ms=round(ANAGRAM_EFFORT_TARGET_MS[item.difficulty] * ability),
            ))
        return responses

    def _learning_responses(self, attempt, ability):
        modules = [self.rng.choice(self.modules[family]) for family in LEARNING_FAMILY_ORDER]
        attempt.learning_plan = {'cycle': attempt.attempt_cycle, 'modules': [module.pk for module in modules]}
        responses = []
        for module in modules:
            blocks = defaultdict(list)
            for item in module.items.all():
                blocks[item.block].append(item)
            accuracy = {1: 0.35, 2: ability, 3: max(0.82, ability)}
            for block, items in blocks.items():
                correct = set(self.rng.sample(items, round(accuracy[block] * len(items))))
                for item in items:
                    selected = item.correct_index if item in correct else (item.correct_index + 1) % len(item.options_uz)
                    responses.append(LearningResponse(
                        attempt=attempt, item=item, cycle=attempt.attempt_cycle,
                        selected_index=selected, is_correct=selected == item.correct_index,
                        response_time_ms=self.rng.randint(19_000, round(85_000 - 46_000 * ability)),
                    ))
        return responses


def seed_completed_assessments(students, rng):
    attempts = defaultdict(dict)
    for attempt in AssessmentAttempt.objects.filter(student__in=students):
        attempts[attempt.student_id][attempt.assessment_type] = attempt
    pending = [
        student for student in students
        if not all(
            key in attempts[student.pk]
            and attempts[student.pk][key].status == AssessmentAttempt.Status.COMPLETED
            and attempts[student.pk][key].config_snapshot.get('demo_fixture') == FIXTURE_VERSION
            for key in AssessmentAttempt.Type.values
        )
    ]
    if not pending:
        return 0
    bank = DemoAssessments(rng)
    reviewer, _ = User.objects.get_or_create(
        email=REVIEWER_EMAIL, defaults={
            'first_name': 'Demo', 'last_name': 'Load Test', 'role': User.Role.TEACHER,
            'is_active': False, 'password': '!',
        },
    )
    if reviewer.role != User.Role.TEACHER or reviewer.is_active:
        raise CommandError('The demo reviewer address must belong to an inactive test teacher.')
    for offset in range(0, len(pending), 30):
        _save_completed_batch(pending[offset:offset + 30], attempts, bank, reviewer)
    return len(pending)


def _save_completed_batch(students, existing, bank, reviewer):
    now = timezone.now()
    new_attempts, updated_attempts = [], []
    responses_by_model = defaultdict(list)
    indicators, overall_scores, recommendations, reviews = [], [], [], []
    for student in students:
        ability = bank.rng.uniform(0.68, 0.96)
        scores = {}
        for key in AssessmentAttempt.Type.values:
            attempt = existing[student.pk].get(key)
            if attempt is None:
                attempt = AssessmentAttempt(student=student, assessment_type=key)
                new_attempts.append(attempt)
            else:
                attempt.attempt_cycle += 1
                updated_attempts.append(attempt)
            attempt.started_at = now - timedelta(minutes=25)
            attempt.completed_at = now
            attempt.status = AssessmentAttempt.Status.COMPLETED
            attempt.time_remaining_seconds = None
            responses, score = bank.prepare(attempt, ability)
            if score is None:
                raise CommandError(f'No fixture score could be calculated for {key}.')
            if calculators.tier_for(score, DEFAULT_LANGUAGE)['key'] == 'foundational':
                raise CommandError(f'Fixture responses for {key} must produce a middle or high score.')
            scores[key] = score
            for response in responses:
                responses_by_model[type(response)].append(response)
            indicators.append(IndicatorScore(student=student, indicator_key=key, score=score))
        overall = calculators.compute_overall_score(scores.values())
        band = calculators.band_for(overall, DEFAULT_LANGUAGE)['key']
        if band == 'foundational':
            raise CommandError('Fixture responses must produce a middle or high overall score.')
        overall_scores.append(OverallScore(
            student=student, score=overall, band=band, programming_aptitude_score=calculators.compute_programming_aptitude(scores),
        ))
        fit = calculators.compute_field_fit(scores)
        recommendations.append(FieldRecommendation(
            student=student, top_field_key=fit['fields'][0]['key'] if fit['available'] else '',
            fit_scores={field['key']: field['score'] for field in fit['fields']},
            completed_indicator_count=len(scores), is_confident=fit['available'],
        ))
        reviews.append(TeacherReview(
            student=student, reviewer=reviewer, approved=True, submitted=True, submitted_at=now, comment=REVIEW_COMMENT,
            rubric_scores={item['key']: bank.rng.randint(3, 5) for item in RUBRIC_ITEMS},
        ))
    AssessmentAttempt.objects.bulk_create(new_attempts, batch_size=250)
    AssessmentAttempt.objects.bulk_update(updated_attempts, [
        'attempt_cycle', 'started_at', 'completed_at', 'status', 'time_remaining_seconds', 'config_snapshot',
        'mcq_phase_score', 'coding_started_at', 'anagram_plan', 'learning_plan',
    ], batch_size=100)
    for model, responses in responses_by_model.items():
        model.objects.bulk_create(responses, batch_size=400)
    _upsert(IndicatorScore, indicators, ['student', 'indicator_key'], ['score', 'computed_at'])
    _upsert(OverallScore, overall_scores, ['student'], ['score', 'band', 'programming_aptitude_score', 'computed_at'])
    _upsert(FieldRecommendation, recommendations, ['student'], [
        'top_field_key', 'fit_scores', 'completed_indicator_count', 'is_confident', 'computed_at',
    ])
    _upsert(TeacherReview, reviews, ['student'], [
        'reviewer', 'submitted', 'submitted_at', 'approved', 'comment', 'rubric_scores', 'flagged',
    ])


def _upsert(model, rows, key, fields):
    model.objects.bulk_create(rows, batch_size=250, update_conflicts=True, unique_fields=key, update_fields=fields)
