from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


# Accounts made by `manage.py seed_test_students` for load testing. The reserved
# `.test` domain is how they are found again (to delete, or to keep them out
# of the public landing-page statistics).
TEST_EMAIL_DOMAIN = 'talabalar.test'

# Accounts that are not real students either: the ones seed_assessment_content
# creates (default login and review-queue roster) and the shared passwordless
# previews. All of these are kept out of the public landing-page statistics.
SAMPLE_STUDENT_EMAILS = (
    'jordan.blake@university.edu', 'amara.osei@university.edu', 'diego.fernandez@university.edu',
    'lin.weichen@university.edu', 'priya.nair@university.edu', 'jonah.miles@university.edu',
    'sofia.marchetti@university.edu',
)
PREVIEW_EMAIL_DOMAIN = 'mindmetric.local'


class UserManager(BaseUserManager):
    """Users sign in with their university email (auth.html's `email` field), not a username."""

    use_in_migrations = True

    def get_by_natural_key(self, email):
        """Login lookup. Accounts are stored in lower case, but people type the
        address as it was given to them, so fall back to ignoring case."""
        try:
            return self.get(email=email)
        except self.model.DoesNotExist:
            matches = list(self.filter(email__iexact=email)[:2])
            if len(matches) != 1:
                raise
            return matches[0]

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('University email is required')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('role', User.Role.ADMIN)
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """
    Backs the identity shown in the sidebar footer ({{ userInitial }}, {{ userName }},
    {{ role }}) and the auth screen's role tabs ('student' | 'teacher' | 'admin'). Teachers are
    provisioned by an admin (accounts.views.TeacherListCreateView).
    """

    class Role(models.TextChoices):
        STUDENT = 'student', 'Student'
        TEACHER = 'teacher', 'Teacher'
        ADMIN = 'admin', 'Admin'

    username = None
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.STUDENT)

    # Student-only display field — e.g. "B.S. Computer Science · Sophomore",
    # shown as {{ studentProgram }} on the results screen and {{ s.program }}
    # in the teacher/admin student lists.
    program = models.CharField(max_length=120, blank=True)

    # Access tokens issued before this instant are rejected (see
    # accounts.authentication.JWTAuthentication). JWTs are stateless, so without
    # it a session left open on another device would outlive a password change
    # by the rest of its 12-hour lifetime. Stamped by a password change and by
    # "sign out everywhere"; null means every unexpired token is still good.
    tokens_valid_after = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return self.email

    @property
    def is_staff_role(self):
        """Admins and teachers both work the student-facing staff screens
        (dashboard, roster, expert review, support inbox)."""
        return self.role in (User.Role.ADMIN, User.Role.TEACHER)

    @property
    def initials(self):
        parts = [p for p in self.get_full_name().split(' ') if p]
        return ''.join(p[0] for p in parts[:2]).upper() or self.email[0].upper()


class StudentProfile(models.Model):
    """
    One-time onboarding survey answers, collected right after a student's
    first login and before they can start any assessment. `completed_at`
    null means the survey hasn't been submitted yet (see
    accounts.permissions.HasCompletedProfile).
    """

    user = models.OneToOneField(User, related_name='student_profile', on_delete=models.CASCADE)
    faculty = models.CharField(max_length=150)
    course = models.CharField(max_length=150)
    group = models.CharField(max_length=150)
    specialization = models.CharField(max_length=150)
    completed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f'{self.user.email} profile'
