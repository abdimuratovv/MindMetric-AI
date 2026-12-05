from django.conf import settings
from django.db import models

from apps.scoring.constants import INDICATOR_CHOICES


class CognitiveQuestion(models.Model):
    """
    One item in the cognitive test's question bank (COGNITIVE_QUESTIONS in the mockup).
    `difficulty` and `indicator_key` are new — the mockup has neither, since it just
    walks a fixed array — and are what apps.scoring.engine.AdaptiveTestingEngine uses
    to pick the next item and to route a correct/incorrect answer into the right
    IndicatorScore bucket.

    The product ships Russian/Uzbek only (no English) — see apps.i18n — so every
    display field is a _ru/_uz pair rather than one language-neutral column.
    `key` is a stable, language-independent identifier used by the seed command's
    upsert lookup (the old code upserted on `prompt`, which broke once there were
    two different-language prompts for "the same" question).
    """

    class QuestionType(models.TextChoices):
        SINGLE = 'single', 'Single choice'
        MULTI = 'multi', 'Multiple choice'
        ESSAY = 'essay', 'Essay / open-ended'

    key = models.SlugField(max_length=60, unique=True)
    category_ru = models.CharField(max_length=60)  # e.g. "Распознавание образов"
    category_uz = models.CharField(max_length=60)  # e.g. "Naqshlarni aniqlash"
    indicator_key = models.CharField(max_length=20, choices=INDICATOR_CHOICES)
    question_type = models.CharField(max_length=10, choices=QuestionType.choices, default=QuestionType.SINGLE)
    prompt_ru = models.TextField()
    prompt_uz = models.TextField()
    options_ru = models.JSONField(default=list, help_text='Ordered list of answer strings, e.g. ["36","40","42","45"]. Empty for essay questions.')
    options_uz = models.JSONField(default=list, help_text='Same order/length as options_ru — correct_indices applies to both. Empty for essay questions.')
    correct_indices = models.JSONField(
        default=list,
        help_text=(
            '0-based option indices that count as correct. Single choice (incl. step-ordering '
            'questions folded into this type): exactly one element. Multiple choice: 2+ elements, '
            'order-independent (exact-set match). Essay: [] (unused — see apps.scoring.essay_grader).'
        ),
    )
    difficulty = models.FloatField(default=0.0, help_text='2PL difficulty (b), roughly -3..3')
    # 2PL discrimination (a) — how sharply P(correct) rises around theta=difficulty; higher
    # means the item separates low/high-ability students more cleanly. Default 1.0 makes an
    # uncalibrated item behave like a 1PL/Rasch item until apps.scoring.calibration estimates
    # a real value for it from response data — see apps.scoring.irt.probability_2pl.
    discrimination = models.FloatField(default=1.0, help_text='2PL discrimination (a), typically 0.3..2.5; 1.0 = uncalibrated default')
    # Pedagogical advice shown only on the student's Results page for questions they didn't
    # answer fully correctly (never during the live test — see apps.scoring.views' mistakes
    # endpoint). Blank until authored; content lives in apps.assessments.feedback_content.
    feedback_ru = models.TextField(blank=True, default='')
    feedback_uz = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['indicator_key', 'difficulty']

    def __str__(self):
        return f'[{self.key}] {self.prompt_ru[:50]}'


class CodingProblem(models.Model):
    """One task in the coding-phase pool (CODING_PROBLEMS in apps.assessments.content) that
    apps.assessments.views.CodingProblemView draws CODING_TASK_CAP distinct picks from per
    algorithmic attempt."""

    slug = models.SlugField(max_length=60, unique=True)
    title_ru = models.CharField(max_length=120)
    title_uz = models.CharField(max_length=120)
    statement_ru = models.TextField()
    statement_uz = models.TextField()
    example_ru = models.TextField()
    example_uz = models.TextField()
    constraints_ru = models.JSONField(default=list)
    constraints_uz = models.JSONField(default=list)
    starter_code_ru = models.TextField()
    starter_code_uz = models.TextField()
    # The JS function apps.assessments.coding_sandbox calls after eval-ing the
    # student's submitted code — language-neutral like test_cases, since the
    # student is expected to keep this exact name across both _ru/_uz starter codes.
    function_name = models.CharField(max_length=60, default='solution')
    # Scoring baseline for the coding phase's time factor (apps.scoring.state_tracker.
    # _score_hybrid) — solving at or under this earns full time credit; solving slower
    # tapers off. Not a hard deadline, unlike the MCQ phase's time_remaining_seconds.
    target_time_seconds = models.PositiveIntegerField(default=300)
    # Authoring tier for the task, used to keep the pool balanced (roughly a third
    # each) and to reason about coverage when curating CODING_PROBLEMS. Unlike
    # CognitiveQuestion.difficulty this is coarse editorial metadata, not an IRT
    # parameter — nothing in apps.scoring reads it. The choice labels stay English
    # because they only ever surface in the Django admin, never to students (student
    # -facing prose is always a _ru/_uz pair — see apps.i18n).
    difficulty = models.CharField(
        max_length=10,
        choices=[('easy', 'Easy'), ('medium', 'Medium'), ('hard', 'Hard')],
        default='medium',
    )
    # Test data itself (input words, expected output) is language-neutral puzzle
    # content, not UI prose, so it stays a single shared field.
    test_cases = models.JSONField(
        default=list,
        help_text=(
            'List of {"input": ..., "expected": ..., "hidden": bool, "label": str}. '
            'hidden=False cases power "Run tests"; the full list powers "Submit solution".'
        ),
    )
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title_ru


class BehavioralCategory(models.Model):
    """
    Legacy: the Likert self-report pattern teamwork/patience/learning_speed used
    before SJT/anagram/learning replaced it. Nothing reads these rows anymore;
    they (and BehavioralItem/BehavioralResponse) are kept only so past students'
    answers aren't lost.
    """

    key = models.CharField(max_length=30, unique=True)
    label_ru = models.CharField(max_length=60)
    label_uz = models.CharField(max_length=60)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name_plural = 'behavioral categories'

    def __str__(self):
        return self.label_ru


class BehavioralItem(models.Model):
    """Legacy Likert statement within a BehavioralCategory — see BehavioralCategory."""

    key = models.SlugField(max_length=60, unique=True)
    category = models.ForeignKey(BehavioralCategory, related_name='items', on_delete=models.CASCADE)
    text_ru = models.TextField()
    text_uz = models.TextField()
    order = models.PositiveSmallIntegerField(default=0)
    # The mockup pairs a positively- and negatively-framed statement per category
    # (e.g. "I keep working..." vs "I feel discouraged..."). This flag lets the
    # scoring engine invert the 1-5 scale before averaging into the indicator.
    reverse_scored = models.BooleanField(default=False)

    class Meta:
        ordering = ['category__order', 'order']

    def __str__(self):
        return self.text_ru[:50]


class LearningModule(models.Model):
    """
    One novel mini-system (invented symbol operations, an invented pseudocode, an
    artificial grammar) the learning_speed indicator teaches from scratch and then
    tests in three feedback blocks — so every student starts from the same zero
    and the score reflects how fast they learn, not what they already knew.
    """

    class Family(models.TextChoices):
        SYMBOLS = 'symbols', 'Symbol language'
        PSEUDOCODE = 'pseudocode', 'Pseudocode'
        GRAMMAR = 'grammar', 'Artificial grammar'

    key = models.SlugField(max_length=60, unique=True)
    family = models.CharField(max_length=12, choices=Family.choices)
    title_ru = models.CharField(max_length=120)
    title_uz = models.CharField(max_length=120)
    rules_ru = models.JSONField(default=list, help_text='Ordered rule lines shown on the study screen.')
    rules_uz = models.JSONField(default=list)
    study_seconds = models.PositiveSmallIntegerField(default=90)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['family', 'key']

    def __str__(self):
        return self.title_ru


class LearningItem(models.Model):
    """One single-choice question inside a LearningModule's block (1..3, harder each block)."""

    key = models.SlugField(max_length=60, unique=True)
    module = models.ForeignKey(LearningModule, related_name='items', on_delete=models.CASCADE)
    block = models.PositiveSmallIntegerField()
    order = models.PositiveSmallIntegerField(default=0)
    prompt_ru = models.TextField()
    prompt_uz = models.TextField()
    # Language-neutral expression/program rendered in monospace under the prompt.
    code = models.TextField(blank=True, default='')
    options_ru = models.JSONField(default=list)
    options_uz = models.JSONField(default=list)
    correct_index = models.PositiveSmallIntegerField()
    # Shown only on the feedback screen after the block is finished — this is the
    # "learn from your mistakes" step the indicator is actually measuring.
    explanation_ru = models.TextField(blank=True, default='')
    explanation_uz = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['module', 'block', 'order']

    def __str__(self):
        return f'[{self.key}] {self.prompt_ru[:50]}'


class SjtScenario(models.Model):
    """
    One situational-judgment item for the teamwork indicator: a team situation with
    four plausible actions. `ratings` is the expert effectiveness of each option
    (4 = most effective … 1 = least), same order as options_ru/options_uz — the
    student picks the best and the worst action and is scored against it.
    """

    key = models.SlugField(max_length=60, unique=True)
    situation_ru = models.TextField()
    situation_uz = models.TextField()
    options_ru = models.JSONField(default=list)
    options_uz = models.JSONField(default=list)
    ratings = models.JSONField(default=list, help_text='Expert rating per option, a permutation of [1, 2, 3, 4].')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['key']

    def __str__(self):
        return f'[{self.key}] {self.situation_ru[:50]}'


class AnagramItem(models.Model):
    """
    One anagram for the patience indicator. Words are language-specific content
    (a Russian student gets Russian words), so each row has one `language` instead
    of a _ru/_uz pair. Unsolvable items have no `answers` — their letters form no
    word, and time/attempts spent on them is the core persistence signal.
    """

    class Difficulty(models.TextChoices):
        EASY = 'easy', 'Easy'
        MEDIUM = 'medium', 'Medium'
        HARD = 'hard', 'Hard'
        UNSOLVABLE = 'unsolvable', 'Unsolvable'

    key = models.SlugField(max_length=60, unique=True)
    language = models.CharField(max_length=2, choices=[('ru', 'Russian'), ('uz', 'Uzbek')])
    difficulty = models.CharField(max_length=10, choices=Difficulty.choices)
    letters = models.CharField(max_length=20, help_text='Uppercase letters to rearrange (shuffled again when served).')
    answers = models.JSONField(default=list, blank=True, help_text='Accepted uppercase words; empty = unsolvable.')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['language', 'difficulty', 'key']

    def __str__(self):
        return f'[{self.key}] {self.letters}'


class AssessmentAttempt(models.Model):
    """
    One student's attempt at one of the ten indicator-specific assessment
    cards. Existence + `status` is what powers the `assessments` cards' status
    badge/CTA ("Available"/"Completed", "Start assessment"/"Retake") and the
    `completed{}` flags gating "View my results" — see apps.scoring.state_tracker.

    Each type maps 1:1 to an indicator key (apps.scoring.constants.INDICATOR_CHOICES)
    and to one reusable UI/scoring pattern — MCQ_TYPES (timed, difficulty-matched
    question bank), HYBRID_TYPES (a subset of MCQ_TYPES whose MCQ phase is
    followed by a coding phase), LEARNING_TYPES, SJT_TYPES and ANAGRAM_TYPES.
    Views/state_tracker dispatch on these sets rather than hardcoding all ten
    types individually.
    """

    class Type(models.TextChoices):
        MATH = 'math', 'Math'
        LOGIC = 'logic', 'Logic'
        ALGORITHMIC = 'algorithmic', 'Algorithmic'
        CREATIVE = 'creative', 'Creative'
        TEAMWORK = 'teamwork', 'Teamwork'
        PATIENCE = 'patience', 'Patience'
        PROBLEM_SOLVING = 'problem_solving', 'Problem solving'
        LEARNING_SPEED = 'learning_speed', 'Learning speed'
        ATTENTION = 'attention', 'Attention'
        IQ = 'iq', 'IQ'

    class Status(models.TextChoices):
        NOT_STARTED = 'not_started', 'Not started'
        IN_PROGRESS = 'in_progress', 'In progress'
        COMPLETED = 'completed', 'Completed'

    MCQ_TYPES = frozenset({
        Type.MATH, Type.LOGIC, Type.ALGORITHMIC, Type.CREATIVE, Type.PROBLEM_SOLVING, Type.ATTENTION, Type.IQ,
    })
    # Persistence on progressively harder anagrams, some unsolvable — see
    # AnagramItem and state_tracker._score_anagram.
    ANAGRAM_TYPES = frozenset({Type.PATIENCE})
    # Situational judgment test: pick the best and worst action per scenario —
    # see SjtScenario and state_tracker._score_sjt.
    SJT_TYPES = frozenset({Type.TEAMWORK})
    # Study a novel mini-system, then apply it across three blocks with feedback
    # between them — see LearningModule and state_tracker._score_learning.
    LEARNING_TYPES = frozenset({Type.LEARNING_SPEED})
    # Subset of MCQ_TYPES whose MCQ phase doesn't finalize the attempt on its own —
    # SubmitMcqView instead calls StudentStateTracker.finish_mcq_phase and hands off
    # to the coding pattern (CodingProblem/CodingSubmission, Start/Run/SubmitCodingView)
    # for a second phase, with state_tracker._score_hybrid blending both phases' results
    # into the one indicator score. algorithmic is the only member: MCQ questions alone
    # can't show whether a student can actually produce working code, so this indicator
    # also runs a real coding task before it's scored.
    HYBRID_TYPES = frozenset({Type.ALGORITHMIC})

    student = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='attempts', on_delete=models.CASCADE)
    assessment_type = models.CharField(max_length=20, choices=Type.choices)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.NOT_STARTED)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    # MCQ types only — the authoritative source for {{ timerLabel }}/{{ timerColor }};
    # the client just ticks a local copy between answer round-trips.
    time_remaining_seconds = models.PositiveIntegerField(null=True, blank=True)
    # HYBRID_TYPES only. mcq_phase_score is the 0-100 result of the MCQ phase alone,
    # stashed by StudentStateTracker.finish_mcq_phase when that phase ends so
    # _score_hybrid can blend it with the coding phase's result once that finishes
    # too — the attempt isn't COMPLETED yet at that point, so it can't go in
    # IndicatorScore. coding_started_at marks when the coding phase began (set by
    # StartCodingView), the baseline _score_hybrid measures elapsed solve time from.
    mcq_phase_score = models.FloatField(null=True, blank=True)
    coding_started_at = models.DateTimeField(null=True, blank=True)
    # Bumped (never reset) each time a COMPLETED attempt is retaken — see
    # StudentStateTracker.start_or_restart_attempt. Responses are no longer deleted on
    # retake (they're tagged with the cycle they were answered in instead), so selection
    # logic (AdaptiveTestingEngine.select_next_question, CodingProblemView) can tell
    # "answered already this run" (cycle == attempt_cycle) apart from "seen in a past
    # attempt" (any earlier cycle) and avoid re-serving the latter while pool allows.
    attempt_cycle = models.PositiveIntegerField(default=1)
    # {field: int} from apps.assessments.limits.snapshot(), frozen when this attempt (or
    # this retake of it) started. The admin can retune question counts at any time; this
    # is what keeps a sitting already under way running on the numbers it began with,
    # with the new ones picked up on the next start. Empty for attempts that predate the
    # field and for indicators with nothing tunable — limits.for_attempt falls back to
    # the live setting in both cases.
    config_snapshot = models.JSONField(default=dict, blank=True)
    # LEARNING_TYPES only: {"cycle": n, "modules": [module_id, ...]} — the modules
    # picked for cycle n, in order. Re-picked whenever the cycle no longer matches.
    learning_plan = models.JSONField(default=dict, blank=True)
    # ANAGRAM_TYPES only: {"cycle": n, "items": [anagram_id, ...]} in serving order.
    anagram_plan = models.JSONField(default=dict, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['student', 'assessment_type'], name='one_attempt_per_type'),
        ]

    def __str__(self):
        return f'{self.student} · {self.assessment_type} · {self.status}'


class CognitiveResponse(models.Model):
    attempt = models.ForeignKey(AssessmentAttempt, related_name='cognitive_responses', on_delete=models.CASCADE)
    question = models.ForeignKey(CognitiveQuestion, on_delete=models.PROTECT)
    selected_indices = models.JSONField(
        default=list, blank=True,
        help_text='0-based option indices the student picked. Single: 1 element. Multi: N elements. Essay: [] (unused).',
    )
    essay_text = models.TextField(blank=True, default='')
    rubric_scores = models.JSONField(
        default=dict, blank=True,
        help_text=(
            '{"position": 2, "argument_quality": 3, "counter_argument": 1, "conclusion": 2} — keys '
            'mirror apps.reviews.models.RUBRIC_ITEMS\' stable-key convention. {} for single/multi rows.'
        ),
    )
    correctness = models.FloatField(
        default=0.0,
        help_text=(
            '0.0-1.0 fractional correctness this response contributes to the indicator average. '
            'Single/multi: 1.0 or 0.0 (exact match). Essay: rubric total / 10 — teacher_rubric_scores '
            'when a teacher has corrected the automatic grade, rubric_scores otherwise.'
        ),
    )
    # Teacher correction of an essay's automatic grade (apps.scoring.essay_review). The
    # automatic `rubric_scores` above is never overwritten, so a reviewer (and anyone
    # auditing the grader later) can always see what the machine gave next to what the
    # teacher decided. Null = no correction, the automatic grade stands.
    teacher_rubric_scores = models.JSONField(
        null=True, blank=True,
        help_text='Same keys as rubric_scores. Null until a teacher corrects the automatic grade.',
    )
    teacher_comment = models.TextField(blank=True, default='')
    teacher_reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='+',
    )
    teacher_reviewed_at = models.DateTimeField(null=True, blank=True)
    response_time_ms = models.PositiveIntegerField(
        null=True, blank=True,
        help_text=(
            'Client-measured time from question display to submission. Null when the client '
            "didn't report it (older clients). Feeds AdaptiveTestingEngine's speed-aware "
            'ability update — see StudentAbilityEstimate.avg_response_ms.'
        ),
    )
    responded_at = models.DateTimeField(auto_now_add=True)
    # Snapshot of attempt.attempt_cycle at answer time — not just a FK-follow, since the
    # attempt's cycle keeps advancing on later retakes while this row must stay pinned to
    # the run it was actually answered in. See AssessmentAttempt.attempt_cycle.
    cycle = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['attempt', 'question', 'cycle'], name='one_response_per_question_per_cycle'),
        ]


class CodingSubmission(models.Model):
    """
    A code snapshot. `is_final=False` rows come from "Run tests" (sample cases only,
    powers {{ testResults }}); the `is_final=True` row comes from "Submit solution"
    (full hidden suite, feeds the `fluency` IndicatorScore).
    """

    attempt = models.ForeignKey(AssessmentAttempt, related_name='coding_submissions', on_delete=models.CASCADE)
    problem = models.ForeignKey(CodingProblem, on_delete=models.PROTECT)
    code = models.TextField()
    is_final = models.BooleanField(default=False)
    test_results = models.JSONField(default=list)
    passed_count = models.PositiveSmallIntegerField(default=0)
    total_count = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    # Client-measured time spent on this problem (shown → submitted), mirroring
    # CognitiveResponse.response_time_ms — needed because the coding phase now runs
    # CODING_TASK_CAP distinct problems per attempt, so a single phase-wide
    # coding_started_at can no longer serve as every problem's own time baseline.
    elapsed_ms = models.PositiveIntegerField(null=True, blank=True)
    # See CognitiveResponse.cycle.
    cycle = models.PositiveIntegerField(default=1)


class LearningResponse(models.Model):
    attempt = models.ForeignKey(AssessmentAttempt, related_name='learning_responses', on_delete=models.CASCADE)
    item = models.ForeignKey(LearningItem, on_delete=models.PROTECT)
    selected_index = models.PositiveSmallIntegerField()
    is_correct = models.BooleanField()
    response_time_ms = models.PositiveIntegerField(null=True, blank=True)
    responded_at = models.DateTimeField(auto_now_add=True)
    # See CognitiveResponse.cycle.
    cycle = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['attempt', 'item', 'cycle'], name='one_learning_response_per_item_per_cycle'),
        ]


class SjtResponse(models.Model):
    attempt = models.ForeignKey(AssessmentAttempt, related_name='sjt_responses', on_delete=models.CASCADE)
    scenario = models.ForeignKey(SjtScenario, on_delete=models.PROTECT)
    best_index = models.PositiveSmallIntegerField()
    worst_index = models.PositiveSmallIntegerField()
    points = models.FloatField(help_text='-2..2 — see state_tracker.sjt_points.')
    response_time_ms = models.PositiveIntegerField(null=True, blank=True)
    responded_at = models.DateTimeField(auto_now_add=True)
    # See CognitiveResponse.cycle.
    cycle = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['attempt', 'scenario', 'cycle'], name='one_sjt_response_per_scenario_per_cycle'),
        ]


class AnagramResponse(models.Model):
    """Created on the first guess; finished once `solved` or `skipped` is set."""

    attempt = models.ForeignKey(AssessmentAttempt, related_name='anagram_responses', on_delete=models.CASCADE)
    item = models.ForeignKey(AnagramItem, on_delete=models.PROTECT)
    solved = models.BooleanField(default=False)
    skipped = models.BooleanField(default=False)
    guesses = models.JSONField(default=list, help_text='Distinct wrong guesses, in order.')
    active_ms = models.PositiveIntegerField(
        default=0, help_text='Client-measured time the student was actually working on this item (tab visible, recent input).',
    )
    responded_at = models.DateTimeField(auto_now=True)
    # See CognitiveResponse.cycle.
    cycle = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['attempt', 'item', 'cycle'], name='one_anagram_response_per_item_per_cycle'),
        ]


class BehavioralResponse(models.Model):
    attempt = models.ForeignKey(AssessmentAttempt, related_name='behavioral_responses', on_delete=models.CASCADE)
    item = models.ForeignKey(BehavioralItem, on_delete=models.PROTECT)
    scale_value = models.PositiveSmallIntegerField(help_text='1 (Strongly Disagree) .. 5 (Strongly Agree)')
    responded_at = models.DateTimeField(auto_now_add=True)
    # See CognitiveResponse.cycle.
    cycle = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['attempt', 'item', 'cycle'], name='one_response_per_item_per_cycle'),
        ]
