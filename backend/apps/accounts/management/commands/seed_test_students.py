"""
Creates realistic test student accounts (Uzbek names, completed onboarding
survey) for local manual and load testing: signing in as many different
students and checking the app stays responsive with a large roster.

    python manage.py seed_test_students                 # top up to 450 students in total
    python manage.py seed_test_students --total 600 --csv test_students.csv
    python manage.py seed_test_students --delete        # remove every account this command made

Every account it makes uses the reserved `.test` email domain (TEST_EMAIL_DOMAIN),
which is how --delete finds them again; real accounts are never touched. All of
them share one password (--password) and the CSV lists each login.

Refuses to run against a remote PostgreSQL database (DATABASE_URL set, e.g.
production on Render/Neon) unless --allow-remote is passed.
"""
import csv
import os
import random

from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import StudentProfile, User

TEST_EMAIL_DOMAIN = 'talabalar.test'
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


def _transliterate(text):
    return (
        text.lower().replace("'", '').replace('ı', 'i').replace('ʻ', '').replace('ʼ', '')
    )


class Command(BaseCommand):
    help = 'Create (or --delete) realistic Uzbek-named test student accounts for local load testing.'

    def add_arguments(self, parser):
        parser.add_argument('--total', type=int, default=450,
                            help='Target number of student accounts in total, existing ones included (default 450).')
        parser.add_argument('--password', default=DEFAULT_PASSWORD, help=f'Shared password (default {DEFAULT_PASSWORD}).')
        parser.add_argument('--csv', default='test_students.csv', help='Where to write the logins (default test_students.csv).')
        parser.add_argument('--seed', type=int, default=2026, help='Random seed, so reruns produce the same names.')
        parser.add_argument('--delete', action='store_true', help='Delete every test account this command created.')
        parser.add_argument('--allow-remote', action='store_true',
                            help='Allow running while DATABASE_URL points at a remote PostgreSQL database.')

    def handle(self, *args, **options):
        if os.environ.get('DATABASE_URL') and not options['allow_remote']:
            raise CommandError(
                'DATABASE_URL is set, so this would write to a remote (possibly production) database. '
                'Unset it to use the local database, or pass --allow-remote if that is really intended.'
            )

        test_students = User.objects.filter(role=User.Role.STUDENT, email__endswith=f'@{TEST_EMAIL_DOMAIN}')
        if options['delete']:
            count = test_students.count()
            test_students.delete()
            self.stdout.write(self.style.SUCCESS(f'Deleted {count} test student accounts.'))
            return

        existing_total = User.objects.filter(role=User.Role.STUDENT).count()
        to_create = options['total'] - existing_total
        if to_create <= 0:
            self.stdout.write(f'Already {existing_total} students (target {options["total"]}); nothing to create.')
            return

        created = self._create(to_create, options['password'], random.Random(options['seed']))
        self._write_csv(options['csv'], options['password'])
        self.stdout.write(self.style.SUCCESS(
            f'Created {len(created)} test students; {existing_total + len(created)} students in total. '
            f'Logins: {os.path.abspath(options["csv"])} (password: {options["password"]})'
        ))

    @transaction.atomic
    def _create(self, count, password, rng):
        # Hashing once and reusing it keeps 450 accounts at seconds, not minutes.
        password_hash = make_password(password)
        taken = set(User.objects.values_list('email', flat=True))
        now = timezone.now()
        users, profiles = [], []
        while len(users) < count:
            female = rng.random() < 0.45
            first = rng.choice(FEMALE_FIRST_NAMES if female else MALE_FIRST_NAMES)
            last = rng.choice(SURNAMES) + ('a' if female else '')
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
            user = User(email=email, first_name=first, last_name=last, role=User.Role.STUDENT, password=password_hash)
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
