"""
Creates realistic test student accounts (Uzbek names, completed onboarding
survey) plus varied assessment results, for manual and load testing: signing
in as many different students, checking the dashboards' statistics with a
realistic roster, and checking the app stays responsive at that size.

    python manage.py seed_test_students                 # top up to 450 students in total
    python manage.py seed_test_students --total 600 --csv test_students.csv
    python manage.py seed_test_students --demo-total 501 --csv demo_students.csv
    python manage.py seed_test_students --repair-names
    python manage.py seed_test_students --delete        # remove every account this command made

Every account it makes uses the reserved `.test` email domain (TEST_EMAIL_DOMAIN),
which is how --delete finds them again; real accounts are never touched. All of
them share one password (--password) and the CSV lists each login.

Results: each new student gets a latent ability, and every indicator they
"completed" gets a score scattered around it, with a COMPLETED attempt dated
in the last few months (some get IN_PROGRESS attempts, some nothing at all).
OverallScore, programming aptitude and the field recommendation are then
computed by the app's own StudentStateTracker, exactly as after a real test.
Some finished students also get a teacher review (submitted or flagged).
Test accounts are left out of the public landing-page statistics.

--demo-total fills the entire reserved cohort with scored responses for all
ten assessments and approvals attributed to an inactive demo reviewer.

Refuses to run against a remote PostgreSQL database (DATABASE_URL set, e.g.
production on Render/Neon) unless --allow-remote is passed.
"""
import csv
import os
import random
import unicodedata
from collections import Counter
from datetime import timedelta

from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import TEST_EMAIL_DOMAIN, StudentProfile, User
from apps.analytics.models import InstitutionSettings
from apps.assessments.models import AssessmentAttempt
from apps.reviews.models import RUBRIC_ITEMS, TeacherReview
from apps.scoring.models import IndicatorScore
from apps.scoring.state_tracker import StudentStateTracker

INDICATORS = [choice for choice, _ in AssessmentAttempt.Type.choices]
DEFAULT_PASSWORD = 'Talaba2026'

MALE_FIRST_NAMES = [
    'Aziz', 'Bobur', 'Jasur', 'Sardor', 'Shoxrux', 'Javohir', 'Doniyor', 'Otabek', 'Sherzod', 'Bekzod',
    'Akmal', 'Anvar', 'Farrux', 'Islom', 'Jahongir', 'Kamron', 'Laziz', 'Mirjalol', 'Nodir', 'Oybek',
    'Rustam', 'Sanjar', 'Temur', 'Ulugbek', 'Xurshid', 'Yusuf', 'Zafar', 'Abdulla', 'Asilbek', 'Bunyod',
    'Dilshod', 'Elyor', 'Hasan', 'Husan', 'Ibrohim', 'Muhammadali', 'Nurbek', 'Ozodbek', 'Quvonch', 'Saidakbar',
    'Shahzod', 'Sirojiddin', 'Umid', 'Xusniddin', 'Alisher', 'Davron', 'Ermek', 'Polat', 'Mansur', 'Ravshan',
    'Ajiniyaz', 'Berdaq', 'Dauletbay', 'Jaksılıq', 'Murat', 'Nurlan', 'Qanat', 'Serjan',
]
FEMALE_FIRST_NAMES = [
    'Dilnoza', 'Madina', 'Malika', 'Mohinur', 'Nilufar', 'Sevara', 'Shahnoza', 'Zarina', 'Gulnora', 'Feruza',
    'Aziza', 'Barno', 'Charos', 'Dildora', 'Durdona', 'Gulchehra', 'Hilola', 'Iroda', 'Kamola', 'Laylo',
    'Maftuna', 'Marjona', 'Muxlisa', 'Nargiza', 'Nodira', 'Oydin', 'Robiya', 'Sabina', 'Sarvinoz', 'Shahlo',
    'Umida', 'Xadicha', 'Yulduz', 'Zuhra', 'Ozoda', 'Mohira', 'Nozima', 'Diyora', 'Fotima', 'Gulruh',
    'Aynura', 'Gulnara', 'Jumagul', 'Saule', 'Zamira', 'Arukhan',
]
# Male form; the female form adds "a" (Karimov -> Karimova).
SURNAMES = [
    'Karimov', 'Rahimov', 'Tursunov', 'Abdullayev', 'Yusupov', 'Ismoilov', 'Xolmatov', 'Ergashev', 'Nazarov', 'Saidov',
    'Qodirov', 'Mirzayev', 'Usmonov', 'Aliyev', 'Hasanov', 'Sobirov', 'Toshpulatov', 'Jurayev', 'Rasulov', 'Normatov',
    'Qosimov', 'Sultonov', 'Haydarov', 'Islomov', 'Murodov', 'Nurmatov', 'Ortiqov', 'Rustamov', 'Shodiyev', 'Umarov',
    'Valiyev', 'Xudoyberdiyev', 'Zokirov', 'Boboyev', 'Davletov', 'Eshmatov', 'Fayzullayev', 'Gafurov', 'Ibragimov', 'Jalilov',
    'Kamolov', 'Latipov', 'Mamatov', 'Niyozov', 'Pardayev', 'Qurbonov', 'Raximberdiyev', 'Safarov', 'Tojiyev', 'Yoqubov',
    'Allambergenov', 'Bekmuratov', 'Dauletov', 'Jumabayev', 'Kalimbetov', 'Orazbayev', 'Seytmuratov',
    'Tleumuratov', 'Utepov', 'Xudaynazarov', 'Yeshmuratov',
]
FACULTIES = {
    'Kompyuter injiniringi': ['Dasturiy injiniring', 'Kompyuter tizimlari', 'Axborot xavfsizligi'],
    'Suniy intellekt': ['Suniy intellekt', "Ma'lumotlar tahlili"],
    'Axborot texnologiyalari': ['Axborot tizimlari', 'Telekommunikatsiya texnologiyalari'],
    'Energetika': ['Elektr energetikasi', 'Muqobil energiya manbalari'],
    'Qurilish': ['Sanoat va fuqaro qurilishi', 'Arxitektura'],
}
COURSES = ['1-kurs', '2-kurs', '3-kurs', '4-kurs']
APOSTROPHES = str.maketrans({character: "'" for character in "‘’ʻʼ`"})


def _name_key(first, last):
    name = unicodedata.normalize('NFKC', f'{first} {last}').casefold().translate(APOSTROPHES)
    return ' '.join(name.split())


def _unused_names(taken, rng):
    names = [
        (first, surname + suffix)
        for first_names, suffix in ((MALE_FIRST_NAMES, ''), (FEMALE_FIRST_NAMES, 'a'))
        for first in first_names
        for surname in SURNAMES
    ]
    names = [(first, last) for first, last in names if _name_key(first, last) not in taken]
    rng.shuffle(names)
    return names


def _transliterate(text):
    return (
        text.lower().replace("'", '').replace('ı', 'i').replace('ʻ', '').replace('ʼ', '')
    )


class Command(BaseCommand):
    help = 'Create (or --delete) realistic Uzbek-named test student accounts for local load testing.'

    def add_arguments(self, parser):
        target = parser.add_mutually_exclusive_group()
        target.add_argument('--total', type=int, default=450,
                            help='Target number of student accounts in total, existing ones included (default 450).')
        target.add_argument('--demo-total', type=int,
                            help='Target number of reserved test accounts, all with ten completed assessments.')
        target.add_argument('--repair-names', action='store_true',
                            help='Replace duplicate or incomplete names on reserved test accounts.')
        parser.add_argument('--password', default=DEFAULT_PASSWORD, help=f'Shared password (default {DEFAULT_PASSWORD}).')
        parser.add_argument('--csv', default='test_students.csv', help='Where to write the logins (default test_students.csv).')
        parser.add_argument('--seed', type=int, default=2026, help='Random seed, so reruns produce the same names.')
        parser.add_argument('--delete', action='store_true', help='Delete every test account this command created.')
        parser.add_argument('--no-results', action='store_true', help='Create accounts only, without test results.')
        parser.add_argument('--skip-csv', action='store_true', help='Do not write a login CSV.')
        parser.add_argument('--allow-remote', action='store_true',
                            help='Allow running while DATABASE_URL points at a remote PostgreSQL database.')

    def handle(self, *args, **options):
        if os.environ.get('DATABASE_URL') and not options['allow_remote']:
            raise CommandError(
                'DATABASE_URL is set, so this would write to a remote (possibly production) database. '
                'Unset it to use the local database, or pass --allow-remote if that is really intended.'
            )

        test_students = User.objects.filter(role=User.Role.STUDENT, email__iendswith=f'@{TEST_EMAIL_DOMAIN}')
        if options['repair_names']:
            if options['delete'] or options['no_results']:
                raise CommandError('--repair-names cannot be combined with --delete or --no-results.')
            renamed, demo_count, shared_names = self._repair_names(random.Random(options['seed']))
            self.stdout.write(
                f'Student name audit: demo_accounts={demo_count}, demo_names_updated={renamed}, '
                f'demo_name_collisions_remaining=0, other_duplicate_name_groups={shared_names}.'
            )
            return
        demo_target = options['demo_total']
        if demo_target is not None:
            if demo_target < 1 or options['no_results'] or options['delete']:
                raise CommandError('--demo-total requires a positive count and completed assessment fixtures.')
            self._complete_demo_cohort(test_students, demo_target, options)
            return
        if options['delete']:
            count = test_students.count()
            test_students.delete()
            self.stdout.write(self.style.SUCCESS(f'Deleted {count} test student accounts.'))
            return

        rng = random.Random(options['seed'])
        existing_total = User.objects.filter(role=User.Role.STUDENT).count()
        to_create = options['total'] - existing_total
        created = []
        if to_create > 0:
            created = self._create(to_create, options['password'], rng)
            if not options['skip_csv']:
                self._write_csv(options['csv'], options['password'])
            self.stdout.write(self.style.SUCCESS(
                f'Created {len(created)} test students; {existing_total + len(created)} students in total. '
                f'Logins: {os.path.abspath(options["csv"])} (password: {options["password"]})'
            ))
        else:
            self.stdout.write(f'Already {existing_total} students (target {options["total"]}); no new accounts.')

        if not options['no_results']:
            # New accounts get results; existing ones only if no test account has any
            # yet (an earlier --no-results run). Reruns never touch results already
            # there, or anything a tester has done by hand since.
            has_results = AssessmentAttempt.objects.filter(student__in=test_students).exists()
            pending = created if has_results else list(test_students)
            if pending:
                self._seed_results(pending, rng)

    def _complete_demo_cohort(self, test_students, target, options):
        from apps.accounts.demo_assessments import seed_completed_assessments

        rng = random.Random(options['seed'])
        with transaction.atomic():
            # Serialize seed runs even on databases without existing demo accounts.
            InstitutionSettings.objects.select_for_update().get(pk=InstitutionSettings.load().pk)
            to_create = max(0, target - test_students.count())
            if to_create:
                self._create(to_create, options['password'], rng)
            students = list(test_students.select_for_update().order_by('pk'))
            completed = seed_completed_assessments(students, rng)
        if not options['skip_csv']:
            self._write_csv(options['csv'], options['password'])
        self.stdout.write(self.style.SUCCESS(
            f'Demo cohort: {len(students)} accounts, {to_create} created, '
            f'{completed} filled with 10 completed, scored assessments and demo approvals.'
        ))

    @transaction.atomic
    def _repair_names(self, rng):
        InstitutionSettings.objects.select_for_update().get(pk=InstitutionSettings.load().pk)
        students = list(User.objects.filter(role=User.Role.STUDENT).order_by('pk').only(
            'email', 'first_name', 'last_name',
        ))
        suffix = f'@{TEST_EMAIL_DOMAIN}'
        demos = [student for student in students if student.email.casefold().endswith(suffix)]
        official_names = Counter(
            _name_key(student.first_name, student.last_name)
            for student in students if not student.email.casefold().endswith(suffix)
        )
        occupied = set(official_names)
        available = _unused_names(
            {_name_key(student.first_name, student.last_name) for student in students}, rng,
        )
        updates = []
        for student in demos:
            key = _name_key(student.first_name, student.last_name)
            if key in occupied or not (student.first_name.strip() and student.last_name.strip()):
                if not available:
                    raise CommandError('The demo name pool is exhausted.')
                student.first_name, student.last_name = available.pop()
                key = _name_key(student.first_name, student.last_name)
                updates.append(student)
            occupied.add(key)
        User.objects.bulk_update(updates, ['first_name', 'last_name'], batch_size=200)
        shared_names = sum(count > 1 for name, count in official_names.items() if name)
        return len(updates), len(demos), shared_names

    @transaction.atomic
    def _create(self, count, password, rng):
        InstitutionSettings.objects.select_for_update().get(pk=InstitutionSettings.load().pk)
        # Hashing once and reusing it keeps 450 accounts at seconds, not minutes.
        password_hash = make_password(password)
        taken = set(User.objects.values_list('email', flat=True))
        names = _unused_names({
            _name_key(first, last)
            for first, last in User.objects.filter(role=User.Role.STUDENT).values_list('first_name', 'last_name')
        }, rng)
        if count > len(names):
            raise CommandError('The demo name pool does not have enough unique names.')
        now = timezone.now()
        users, profiles = [], []
        for first, last in names[:count]:
            base = f'{_transliterate(first)}.{_transliterate(last)}'
            email = f'{base}@{TEST_EMAIL_DOMAIN}'
            suffix = 2
            while email in taken:
                email = f'{base}{suffix}@{TEST_EMAIL_DOMAIN}'
                suffix += 1
            taken.add(email)

            faculty = rng.choice(list(FACULTIES))
            course = rng.choice(COURSES)
            year = 25 - COURSES.index(course)  # 1-kurs entered in 2025, 4-kurs in 2022
            user = User(
                email=email, first_name=first, last_name=last, role=User.Role.STUDENT, password=password_hash,
                date_joined=now - timedelta(days=rng.randint(30, 120), minutes=rng.randint(0, 1440)),
            )
            users.append(user)
            profiles.append(StudentProfile(
                user=user,
                faculty=faculty,
                course=course,
                # Faculty digit + course digit + one of 3 parallel groups, e.g. 213-24: ~60 groups of 6-8.
                group=f'{list(FACULTIES).index(faculty) + 1}{COURSES.index(course) + 1}{rng.randint(1, 3)}-{year}',
                specialization=rng.choice(FACULTIES[faculty]),
                completed_at=now,
            ))

        User.objects.bulk_create(users, batch_size=200)
        StudentProfile.objects.bulk_create(profiles, batch_size=200)
        return users

    @transaction.atomic
    def _seed_results(self, students, rng):
        now = timezone.now()
        attempts, scores, reviews = [], [], []
        finished = []
        for student in students:
            roll = rng.random()
            if roll < 0.15:
                continue  # registered, never started a test
            # 60% finish every indicator; the rest stopped part way.
            done_count = len(INDICATORS) if roll >= 0.40 else rng.randint(1, len(INDICATORS) - 1)
            done = rng.sample(INDICATORS, done_count)
            ability = min(max(rng.gauss(60, 14), 15), 95)
            joined = student.date_joined
            for key in done:
                completed_at = joined + timedelta(seconds=rng.randint(3600, max(3601, int((now - joined).total_seconds()))))
                attempts.append(AssessmentAttempt(
                    student=student, assessment_type=key, status=AssessmentAttempt.Status.COMPLETED,
                    started_at=completed_at - timedelta(minutes=rng.randint(8, 40)), completed_at=completed_at,
                ))
                score = round(min(max(rng.gauss(ability, 11), 3), 100))
                scores.append(IndicatorScore(student=student, indicator_key=key, score=score))
            # Some of the partial students left one test open.
            remaining = [k for k in INDICATORS if k not in done]
            if remaining and rng.random() < 0.5:
                attempts.append(AssessmentAttempt(
                    student=student, assessment_type=rng.choice(remaining),
                    status=AssessmentAttempt.Status.IN_PROGRESS, started_at=now - timedelta(days=rng.randint(0, 10)),
                ))
            if done_count == len(INDICATORS):
                finished.append(student)

        AssessmentAttempt.objects.bulk_create(attempts, batch_size=500)
        IndicatorScore.objects.bulk_create(scores, batch_size=500)

        # The app's own scoring code, so the overall/aptitude/field numbers are
        # exactly what a real student with these indicator scores would get.
        tracker = StudentStateTracker()
        scored = {s.student_id for s in scores}
        for student in students:
            if student.id in scored:
                tracker._recompute_overall_score(student)

        # Reviews are credited to the institution's own staff, preferring real
        # teachers/admins over the shared passwordless accounts (@mindmetric.local).
        staff = list(User.objects.filter(role__in=(User.Role.TEACHER, User.Role.ADMIN))
                     .exclude(email__endswith='@mindmetric.local'))
        staff = staff or list(User.objects.filter(role__in=(User.Role.TEACHER, User.Role.ADMIN)))
        for student in finished:
            roll = rng.random()
            if roll < 0.30:
                reviews.append(TeacherReview(
                    student=student, reviewer=rng.choice(staff) if staff else None, submitted=True, submitted_at=now - timedelta(days=rng.randint(0, 20)),
                    rubric_scores={item['key']: rng.randint(2, 5) for item in RUBRIC_ITEMS},
                ))
            elif roll < 0.36:
                reviews.append(TeacherReview(student=student, flagged=True))
        TeacherReview.objects.bulk_create(reviews, batch_size=500)

        self.stdout.write(self.style.SUCCESS(
            f'Results: {len(scored)} students scored ({len(finished)} finished every test), '
            f'{len(attempts)} attempts, {len(reviews)} teacher reviews.'
        ))

    def _write_csv(self, path, password):
        rows = (
            User.objects.filter(role=User.Role.STUDENT, email__endswith=f'@{TEST_EMAIL_DOMAIN}')
            .select_related('student_profile').order_by('last_name', 'first_name')
        )
        with open(path, 'w', newline='', encoding='utf-8-sig') as handle:  # BOM so Excel reads UTF-8
            writer = csv.writer(handle)
            writer.writerow(['Familiya', 'Ism', 'Email', 'Parol', 'Fakultet', 'Kurs', 'Guruh'])
            for user in rows:
                profile = user.student_profile
                writer.writerow([user.last_name, user.first_name, user.email, password,
                                 profile.faculty, profile.course, profile.group])
