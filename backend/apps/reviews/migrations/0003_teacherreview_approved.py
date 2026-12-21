from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('reviews', '0002_alter_teacherreview_rubric_scores'),
    ]

    operations = [
        migrations.AddField(
            model_name='teacherreview',
            name='approved',
            field=models.BooleanField(default=False),
        ),
    ]
