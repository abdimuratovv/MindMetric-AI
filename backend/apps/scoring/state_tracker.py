"""
StudentStateTracker — gives the mockup's in-memory `Component.state`
(`completed{}`, per-attempt progress, timers) a server-side home so a
session survives a refresh. See ARCHITECTURE.md §5.
"""
from django.utils import timezone

from apps.assessments import limits
from apps.assessments.models import AssessmentAttempt, CodingSubmission
from apps.i18n import DEFAULT_LANGUAGE

from . import achievements, calculators
from .models import Achievement, FieldRecommendation, IndicatorScore, OverallScore

# Per-item answer time (seconds) that still earns full speed credit, by block.
LEARNING_BLOCK_TARGET_SECONDS = {1: 30, 2: 45, 3: 60}

# SJT points per pick, keyed by the picked option's expert rating (4 best … 1 worst).
# Choosing the expert-worst as "best" (or vice versa) costs a point, so random
# guessing averages ~0.25 of 2 per scenario rather than half marks.
SJT_BEST_POINTS = {4: 1.0, 3: 0.5, 2: 0.0, 1: -1.0}
SJT_WORST_POINTS = {1: 1.0, 2: 0.5, 3: 0.0, 4: -1.0}


def sjt_points(ratings: list[int], best_index: int, worst_index: int) -> float:
    return SJT_BEST_POINTS[ratings[best_index]] + SJT_WORST_POINTS[ratings[worst_index]]


# Anagram effort saturates at this much active time / this many distinct wrong
# guesses on one item, so waiting it out indefinitely earns nothing extra.
ANAGRAM_EFFORT_TARGET_MS = {'easy': 45_000, 'medium': 60_000, 'hard': 90_000, 'unsolvable': 90_000}
ANAGRAM_EFFORT_TARGET_GUESSES = {'easy': 3, 'medium': 4, 'hard': 6, 'unsolvable': 6}
# Unsolvable items carry the most weight: only persistence can score there.
ANAGRAM_GROUP_WEIGHTS = {'unsolvable': 0.5, 'hard': 0.35, 'warmup': 0.15}


class StudentStateTracker:
    def get_or_create_attempt(self, student, assessment_type: str) -> AssessmentAttempt:
        attempt, _ = AssessmentAttempt.objects.get_or_create(
            student=student, assessment_type=assessment_type,
        )
        return attempt

    def start_or_restart_attempt(self, student, assessment_type: str, *, time_remaining_seconds=None) -> AssessmentAttempt:
        """
        Shared by every Start*View. There's exactly one
        AssessmentAttempt row per (student, assessment_type) — the "Retake" button
        reuses it rather than creating a new one. A COMPLETED attempt's prior answers
        are no longer deleted here: they're left in place, tagged with the
        attempt_cycle they were answered in, and `attempt_cycle` is bumped so this
        run starts "empty" (every count/exclusion query elsewhere scopes to the
        *current* cycle). Keeping old rows around — instead of wiping them — is what
        lets AdaptiveTestingEngine.select_next_question and CodingProblemView avoid
        re-serving the same questions/tasks a retake would otherwise get, since the
        prior cycle's picks are still there to exclude.
        """
        attempt = self.get_or_create_attempt(student, assessment_type)
        if attempt.status == AssessmentAttempt.Status.COMPLETED:
            attempt.attempt_cycle += 1
            attempt.status = AssessmentAttempt.Status.NOT_STARTED
            attempt.completed_at = None
            attempt.mcq_phase_score = None
            attempt.coding_started_at = None
        if attempt.status == AssessmentAttempt.Status.NOT_STARTED:
            attempt.status = AssessmentAttempt.Status.IN_PROGRESS
            attempt.started_at = timezone.now()
            # Question counts are admin-tunable mid-term, so pin the ones this sitting
            # runs on here (limits.for_attempt reads them back) — the same reason
            # time_remaining_seconds is snapshotted rather than recomputed per request.
            attempt.config_snapshot = limits.snapshot(assessment_type)
            if time_remaining_seconds is not None:
                attempt.time_remaining_seconds = time_remaining_seconds
            attempt.save()
        return attempt

    def get_resume_state(self, student) -> dict:
        """Shape consumed by the selection screen's `assessments` cards."""
        attempts = {a.assessment_type: a for a in AssessmentAttempt.objects.filter(student=student)}
        result = {}
        for assessment_type in AssessmentAttempt.Type.values:
            attempt = attempts.get(assessment_type)
            result[assessment_type] = {
                'status': attempt.status if attempt else AssessmentAttempt.Status.NOT_STARTED,
                'time_remaining_seconds': attempt.time_remaining_seconds if attempt else None,
            }
        result['any_completed'] = any(
            v['status'] == AssessmentAttempt.Status.COMPLETED for v in result.values()
            if isinstance(v, dict)
        )
        return result

    def finish_mcq_phase(self, attempt: AssessmentAttempt) -> None:
        """
        Called by SubmitMcqView for a HYBRID_TYPES attempt instead of complete_attempt —
        the attempt isn't done yet (the coding phase is next), so this just stashes the
        MCQ phase's own score onto the attempt for _score_hybrid to blend in later,
        without touching `status`/`completed_at`.
        """
        responses = attempt.cognitive_responses.filter(cycle=attempt.attempt_cycle).select_related('question')
        attempt.mcq_phase_score = self.mcq_score(responses) or 0
        attempt.save(update_fields=['mcq_phase_score'])

    def start_coding_phase(self, attempt: AssessmentAttempt) -> None:
        """Called by StartCodingView — marks when the coding phase began, the baseline
        _score_hybrid measures elapsed solve time against target_time_seconds from."""
        attempt.coding_started_at = timezone.now()
        attempt.save(update_fields=['coding_started_at'])

    def complete_attempt(self, attempt: AssessmentAttempt) -> dict:
        """
        Returns {'score': int|None, 'achievement': Achievement|None} — `score`
        is this attempt's just-computed indicator score (None if nothing could
        be scored, e.g. an empty attempt), and `achievement` is set only when
        this submission newly earned or upgraded a badge, so the frontend's
        completion screen can react to *that* precisely rather than re-deriving
        it from a separately fetched achievement list.
        """
        attempt.status = AssessmentAttempt.Status.COMPLETED
        attempt.completed_at = timezone.now()
        attempt.save(update_fields=['status', 'completed_at'])

        result = {'score': None, 'achievement': None}
        if attempt.assessment_type in AssessmentAttempt.HYBRID_TYPES:
            result = self._score_hybrid(attempt)
        elif attempt.assessment_type in AssessmentAttempt.MCQ_TYPES:
            result = self._score_mcq(attempt)
        elif attempt.assessment_type in AssessmentAttempt.ANAGRAM_TYPES:
            result = self._score_anagram(attempt)
        elif attempt.assessment_type in AssessmentAttempt.LEARNING_TYPES:
            result = self._score_learning(attempt)
        elif attempt.assessment_type in AssessmentAttempt.SJT_TYPES:
            result = self._score_sjt(attempt)

        self._recompute_overall_score(attempt.student)
        return result

    # -- per-assessment indicator scoring -------------------------------------------------

    def _score_mcq(self, attempt: AssessmentAttempt) -> dict:
        responses = attempt.cognitive_responses.filter(cycle=attempt.attempt_cycle).select_related('question')
        return self._save_attempt_score(attempt, self.mcq_score(responses))

    @staticmethod
    def mcq_score(responses) -> int | None:
        results = [response.correctness for response in responses]
        return round(100 * sum(results) / len(results)) if results else None

    def _score_hybrid(self, attempt: AssessmentAttempt) -> dict:
        """
        Blends the MCQ phase's score (attempt.mcq_phase_score, stashed by
        finish_mcq_phase) with the coding phase's result: 0.4 x mcq + 0.6 x coding,
        weighted toward coding since it's the more direct signal of whether the
        student can actually produce working code, not just reason about it.

        The coding phase now runs CODING_TASK_CAP distinct problems (not one), so
        the coding portion is the *average* of each problem's own correctness x
        time_factor — one final submission per problem (CodingProblemView never
        re-offers a problem this cycle already has an is_final submission for, so
        there's normally exactly one; if a client ever double-submits, only the
        latest counts):
          - correctness: passed/total on that problem's full hidden suite.
          - time_factor: full credit at or under that problem's target_time_seconds
            (measured from the client-reported elapsed_ms, not a single phase-wide
            clock), tapering linearly to a 0.7 floor by 2x that target.
        """
        finals = list(
            attempt.coding_submissions.filter(cycle=attempt.attempt_cycle, is_final=True)
            .select_related('problem').order_by('created_at')
        )
        return self._save_attempt_score(attempt, self.hybrid_score(attempt.mcq_phase_score, finals))

    @staticmethod
    def hybrid_score(mcq_phase_score, finals) -> int | None:
        if not finals or mcq_phase_score is None:
            return None

        latest_by_problem = {sub.problem_id: sub for sub in finals}  # last-write-wins, in created_at order

        per_problem_scores = []
        for sub in latest_by_problem.values():
            if sub.total_count == 0:
                continue
            correctness = 100 * sub.passed_count / sub.total_count
            target = sub.problem.target_time_seconds
            elapsed = sub.elapsed_ms / 1000 if sub.elapsed_ms is not None else target
            time_factor = 1.0 if elapsed <= target else max(0.7, 1 - 0.3 * (elapsed - target) / target)
            per_problem_scores.append(correctness * time_factor)
        if not per_problem_scores:
            return None

        coding_score = sum(per_problem_scores) / len(per_problem_scores)
        return round(0.4 * mcq_phase_score + 0.6 * coding_score)

    def _score_anagram(self, attempt: AssessmentAttempt) -> dict:
        """
        Each item is worth 1 if solved; otherwise its effort — 70% active time and
        30% distinct wrong guesses, each capped at its difficulty's target. Speed on
        solved items is deliberately ignored. Items are averaged per group
        (unsolvable / hard / easy+medium warm-up) and the groups weighted by
        ANAGRAM_GROUP_WEIGHTS.
        """
        responses = attempt.anagram_responses.filter(cycle=attempt.attempt_cycle).select_related('item')
        return self._save_attempt_score(attempt, self.anagram_score(responses))

    @staticmethod
    def anagram_score(responses) -> int | None:
        groups = {}
        for r in responses:
            difficulty = r.item.difficulty
            if r.solved:
                value = 1.0
            else:
                time_part = min(1.0, r.active_ms / ANAGRAM_EFFORT_TARGET_MS[difficulty])
                guess_part = min(1.0, len(r.guesses) / ANAGRAM_EFFORT_TARGET_GUESSES[difficulty])
                value = 0.7 * time_part + 0.3 * guess_part
            group = difficulty if difficulty in ('unsolvable', 'hard') else 'warmup'
            groups.setdefault(group, []).append(value)
        if not groups:
            return None

        total_weight = sum(ANAGRAM_GROUP_WEIGHTS[g] for g in groups)
        weighted = sum(ANAGRAM_GROUP_WEIGHTS[g] * sum(v) / len(v) for g, v in groups.items())
        return round(100 * weighted / total_weight)

    def _score_learning(self, attempt: AssessmentAttempt) -> dict:
        """
        Per module, then averaged across modules:
          - 50% learning gain from block 1 to block 3 — normalized gain
            (acc3 - acc1) / (1 - acc1), floored at 0; a student already perfect in
            block 1 has no room to gain, so their block-3 accuracy stands in for it.
          - 30% block-3 accuracy (the hardest block, after two rounds of feedback).
          - 20% speed on correctly answered items: full credit within the block's
            target time, tapering linearly to 0 at 3x the target.
        """
        responses = attempt.learning_responses.filter(cycle=attempt.attempt_cycle).select_related('item')
        return self._save_attempt_score(attempt, self.learning_score(responses))

    @staticmethod
    def learning_score(responses) -> int | None:
        by_module = {}
        for r in responses:
            by_module.setdefault(r.item.module_id, []).append(r)
        if not by_module:
            return None

        module_scores = []
        for rows in by_module.values():
            def accuracy(block):
                block_rows = [r for r in rows if r.item.block == block]
                return sum(r.is_correct for r in block_rows) / len(block_rows) if block_rows else 0.0

            acc1, acc3 = accuracy(1), accuracy(3)
            gain = acc3 if acc1 >= 1 else max(0.0, (acc3 - acc1) / (1 - acc1))

            speed_factors = []
            for r in rows:
                if not r.is_correct:
                    continue
                target = LEARNING_BLOCK_TARGET_SECONDS[r.item.block]
                elapsed = r.response_time_ms / 1000 if r.response_time_ms is not None else target
                speed_factors.append(1.0 if elapsed <= target else max(0.0, 1 - (elapsed - target) / (2 * target)))
            speed = sum(speed_factors) / len(speed_factors) if speed_factors else 0.0

            module_scores.append(0.5 * gain + 0.3 * acc3 + 0.2 * speed)

        return round(100 * sum(module_scores) / len(module_scores))

    def _score_sjt(self, attempt: AssessmentAttempt) -> dict:
        """Share of the maximum 2 points per scenario, floored at 0 — see sjt_points."""
        points = list(attempt.sjt_responses.filter(cycle=attempt.attempt_cycle).values_list('points', flat=True))
        return self._save_attempt_score(attempt, self.sjt_score(points))

    @staticmethod
    def sjt_score(points) -> int | None:
        return round(100 * max(0.0, sum(points)) / (2 * len(points))) if points else None

    def _save_attempt_score(self, attempt, score):
        if score is None:
            return {'score': None, 'achievement': None}
        return self._upsert_indicator_score(attempt.student, attempt.assessment_type, score)

    def _upsert_indicator_score(self, student, indicator_key: str, score: int) -> dict:
        score = max(0, min(100, score))
        IndicatorScore.objects.update_or_create(
            student=student, indicator_key=indicator_key, defaults={'score': score},
        )
        return {'score': score, 'achievement': self._award_achievement_if_earned(student, indicator_key, score)}

    def _award_achievement_if_earned(self, student, indicator_key: str, score: int):
        """
        Awards/upgrades the Achievement badge for this indicator if `score`
        newly qualifies for a higher tier than the student already holds.
        Returns the Achievement only when it was newly created or upgraded —
        None otherwise, so callers can distinguish "nothing to celebrate" from
        "already had this badge".
        """
        tier = achievements.tier_for_score(score)
        if tier is None:
            return None
        existing = Achievement.objects.filter(student=student, indicator_key=indicator_key).first()
        if existing and achievements.TIER_ORDER[existing.tier] >= achievements.TIER_ORDER[tier]:
            return None
        achievement, _ = Achievement.objects.update_or_create(
            student=student, indicator_key=indicator_key, defaults={'tier': tier, 'score': score},
        )
        return achievement

    def _recompute_overall_score(self, student) -> None:
        scores_by_key = dict(IndicatorScore.objects.filter(student=student).values_list('indicator_key', 'score'))
        if not scores_by_key:
            return
        overall = calculators.compute_overall_score(scores_by_key.values())
        # `band` here is a stable, language-independent bucket key (not display text —
        # every read path recomputes localized text fresh via calculators.band_for(lang)).
        band_info = calculators.band_for(overall, DEFAULT_LANGUAGE)
        OverallScore.objects.update_or_create(
            student=student, defaults={
                'score': overall,
                'band': band_info['key'],
                'programming_aptitude_score': calculators.compute_programming_aptitude(scores_by_key),
            },
        )
        self._recompute_field_recommendation(student, scores_by_key)

    def _recompute_field_recommendation(self, student, scores_by_key: dict) -> None:
        fit = calculators.compute_field_fit(scores_by_key)
        top_field_key = fit['fields'][0]['key'] if fit['available'] else ''
        FieldRecommendation.objects.update_or_create(
            student=student, defaults={
                'top_field_key': top_field_key,
                'fit_scores': {f['key']: f['score'] for f in fit['fields']},
                'completed_indicator_count': len(scores_by_key),
                'is_confident': fit['available'],
            },
        )
