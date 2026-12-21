from django.contrib.auth.hashers import make_password
from django.db import migrations
from django.utils import timezone

EMAIL = 'tleubaevagulnur3839@university.edu'
PASSWORD = '12345678'


def make_teacher(apps, schema_editor):
    """Gulnur Tleubaeva is a teacher but signed up as a student. Runs once, so
    a password changed afterwards stays."""
    User = apps.get_model('accounts', 'User')
    if not User.objects.exists():
        return  # a fresh database has nobody to fix
    user = (User.objects.filter(email__iexact=EMAIL).first()
            or User(email=EMAIL, first_name='Gulnur', last_name='Tleubaeva'))
    if user.role == 'teacher':
        return
    user.role = 'teacher'
    user.password = make_password(PASSWORD)
    user.is_active = True
    user.tokens_valid_after = timezone.now()  # end the open student session
    user.save()


class Migration(migrations.Migration):

    dependencies = [('accounts', '0003_user_tokens_valid_after')]

    operations = [migrations.RunPython(make_teacher, migrations.RunPython.noop)]
