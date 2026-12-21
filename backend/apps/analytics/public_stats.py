from django.db.models import Count, Q

from apps.accounts.models import PREVIEW_EMAIL_DOMAIN, SAMPLE_STUDENT_EMAILS, TEST_EMAIL_DOMAIN, User
from apps.scoring.models import OverallScore


def public_students():
    return User.objects.filter(role=User.Role.STUDENT).exclude(
        Q(email__iendswith=f'@{TEST_EMAIL_DOMAIN}')
        | Q(email__iendswith=f'@{PREVIEW_EMAIL_DOMAIN}')
        | Q(email__in=SAMPLE_STUDENT_EMAILS)
    )


def public_assessment_totals(students):
    return OverallScore.objects.filter(student__in=students).aggregate(
        assessed=Count('pk'),
        reviewed=Count('pk', filter=Q(
            student__reviews_received__submitted=True,
            student__reviews_received__reviewer__role=User.Role.TEACHER,
        )),
        approved=Count('pk', filter=Q(
            student__reviews_received__submitted=True,
            student__reviews_received__approved=True,
            student__reviews_received__reviewer__role=User.Role.TEACHER,
        )),
    )
