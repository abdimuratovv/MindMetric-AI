from rest_framework.permissions import BasePermission

from .models import User


class _HasRole(BasePermission):
    role = None

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == self.role
        )


class IsStudent(_HasRole):
    role = User.Role.STUDENT


class IsAdmin(_HasRole):
    role = User.Role.ADMIN


class IsTeacher(_HasRole):
    role = User.Role.TEACHER


class IsStaffMember(BasePermission):
    """Admin or teacher — the shared staff screens (dashboard, students,
    expert review, support inbox, question bank, test settings). Admin-only areas keep IsAdmin."""

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_staff_role)


class HasCompletedProfile(BasePermission):
    """Gate for the test-start endpoints — denies students who haven't
    submitted the one-time onboarding survey yet (StudentProfile.completed_at
    is null). Always paired with IsStudent, so non-students never reach this."""

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        profile = getattr(user, 'student_profile', None)
        return bool(profile and profile.completed_at is not None)
