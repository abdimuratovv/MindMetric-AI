from rest_framework import serializers

from .catalogue import SUBJECTS_BY_KEY
from .models import IndependentTopic


class IndependentTopicSerializer(serializers.ModelSerializer):
    """What teachers read and write. Pass `modules` (the published ones) in the context."""

    subject = serializers.ChoiceField(choices=list(SUBJECTS_BY_KEY))
    hours = serializers.IntegerField(min_value=1, max_value=200)

    class Meta:
        model = IndependentTopic
        fields = ['id', 'subject', 'semester', 'title_uz', 'title_ru', 'hours', 'module_key']

    def validate_module_key(self, value):
        # A link whose module was withdrawn later may stay; a new one must lead somewhere.
        unchanged = self.instance is not None and value == self.instance.module_key
        if value and not unchanged and value not in self.context['modules']:
            raise serializers.ValidationError('Unknown module.')
        return value

    def validate(self, attrs):
        subject = attrs.get('subject') or self.instance.subject
        semester = attrs.get('semester') or self.instance.semester
        if semester not in [row['number'] for row in SUBJECTS_BY_KEY[subject]['semesters']]:
            raise serializers.ValidationError({'semester': 'Unknown semester.'})
        return attrs

    def create(self, validated_data):
        topic = IndependentTopic(**validated_data)
        topic.move_to_end()
        topic.save()
        return topic

    def update(self, instance, validated_data):
        before = (instance.subject, instance.semester)
        for field, value in validated_data.items():
            setattr(instance, field, value)
        if (instance.subject, instance.semester) != before:
            instance.move_to_end()
        instance.save()
        return instance
