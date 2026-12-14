from django.db import migrations

from apps.curriculum.official_topics import OFFICIAL_TOPICS


def load(apps, schema_editor):
    topic = apps.get_model('curriculum', 'IndependentTopic')
    topic.objects.bulk_create([
        topic(subject=subject, semester=semester, position=position,
              title_uz=title_uz, title_ru=title_ru, hours=hours, module_key=module_key)
        for (subject, semester), rows in OFFICIAL_TOPICS.items()
        for position, (title_uz, title_ru, hours, module_key) in enumerate(rows, start=1)
    ])


class Migration(migrations.Migration):

    dependencies = [('curriculum', '0002_independent_topic')]

    # Reversing keeps the rows: 0002 drops the table anyway.
    operations = [migrations.RunPython(load, migrations.RunPython.noop)]
