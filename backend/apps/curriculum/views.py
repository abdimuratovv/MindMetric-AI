from django.conf import settings
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import HasCompletedProfile, IsStaffMember, IsStudent, IsTeacher
from apps.development.models import DevelopmentModule
from apps.development.permissions import IsDevelopmentEnabled
from apps.i18n import get_language

from .catalogue import FILE_KEYS, LECTURE_HOURS, SUBJECTS, SUBJECTS_BY_KEY, lecture_key
from .models import MAX_FILE_BYTES, CurriculumFile, IndependentTopic, InvalidCurriculumFile, store_file
from .serializers import IndependentTopicSerializer

ERRORS = {
    'missing': {'uz': 'Fayl tanlanmagan.', 'ru': 'Файл не выбран.'},
    'not_pdf': {'uz': 'Faqat PDF fayl yuklash mumkin.', 'ru': 'Можно загрузить только файл PDF.'},
    'too_large': {'uz': 'Fayl hajmi 10 MB dan oshmasligi kerak.', 'ru': 'Размер файла не должен превышать 10 МБ.'},
}
# Keyed by the first field the serializer refused.
TOPIC_ERRORS = {
    'title_uz': {'uz': 'Mavzuning o‘zbekcha nomini kiriting (300 belgigacha).', 'ru': 'Введите название темы на узбекском (до 300 символов).'},
    'title_ru': {'uz': 'Ruscha nom 300 belgidan oshmasligi kerak.', 'ru': 'Название на русском не должно превышать 300 символов.'},
    'hours': {'uz': 'Soat 1 dan 200 gacha butun son bo‘lishi kerak.', 'ru': 'Часы — целое число от 1 до 200.'},
    'semester': {'uz': 'Bu fanda bunday semestr yo‘q.', 'ru': 'В этой дисциплине нет такого семестра.'},
    'module_key': {'uz': 'Tanlangan modul e’lon qilinmagan.', 'ru': 'Выбранный модуль не опубликован.'},
}
TOPIC_ERROR = {'uz': 'Mavzu ma’lumotlari noto‘g‘ri.', 'ru': 'Данные темы заполнены неверно.'}


def _published_modules(language):
    """{module key: {key, cluster, title}} — only what students can really open."""
    if not settings.DEVELOPMENT_CLUSTER1_ENABLED:
        return {}
    modules = {}
    # Newest version first (Meta.ordering), so setdefault keeps the current one.
    rows = DevelopmentModule.objects.filter(status=DevelopmentModule.Status.PUBLISHED)
    for key, cluster, title_uz, title_ru in rows.values_list('key', 'cluster', 'title_uz', 'title_ru'):
        modules.setdefault(key, {'key': key, 'cluster': cluster,
                                 'title': (title_ru or title_uz) if language == 'ru' else title_uz})
    return modules


class CurriculumView(APIView):
    """GET /api/curriculum/ (staff) — syllabi, lectures, uploaded files, independent-work topics and modules."""

    permission_classes = [IsStaffMember]

    def get(self, request):
        language = get_language(request)
        sizes = dict(CurriculumFile.objects.values_list('key', 'byte_size'))
        modules = _published_modules(language)
        topics = {}
        for row in IndependentTopicSerializer(IndependentTopic.objects.all(), many=True).data:
            topics.setdefault((row['subject'], row['semester']), []).append(row)

        def lecture(subject, semester, number, row):
            title_uz, details_uz, title_ru, details_ru = row
            key = lecture_key(subject['key'], semester['number'], number)
            return {
                'number': number,
                'title': title_ru if language == 'ru' else title_uz,
                'details': details_ru if language == 'ru' else details_uz,
                'hours': LECTURE_HOURS,
                'file': {'key': key, 'size': sizes.get(key)},
                'modules': [{**modules[module], 'partial': partial}
                            for module, partial in semester['modules'].get(number, []) if module in modules],
            }

        return Response({'modules': list(modules.values()), 'subjects': [{
            **{field: subject[field] for field in ('key', 'code', 'year', 'credits', 'hours')},
            'title': subject['title'][language],
            'department': subject['department'][language],
            'approval': subject['approval'][language],
            'translated': language == 'ru' and subject['ru_is_translation'],
            'documents': [{'key': key, 'language': lang, 'size': sizes.get(key)} for key, lang in subject['documents']],
            'semesters': [{
                'number': semester['number'],
                'lectures': [lecture(subject, semester, number, row)
                             for number, row in enumerate(semester['lectures'], start=1)],
                'independent_topics': topics.get((subject['key'], semester['number']), []),
            } for semester in subject['semesters']],
            'methods': [{'title': title[language], 'module': modules[module]}
                        for title, module in subject['methods'] if module in modules],
        } for subject in SUBJECTS]})


class CurriculumFileView(APIView):
    """GET (staff) / PUT multipart `file` (teacher) /api/curriculum/files/<key>/."""

    parser_classes = [MultiPartParser]

    def get_permissions(self):
        return [IsTeacher()] if self.request.method == 'PUT' else [IsStaffMember()]

    def get(self, request, key):
        stored = get_object_or_404(CurriculumFile, key=key)
        response = HttpResponse(bytes(stored.data), content_type='application/pdf')
        response['Content-Disposition'] = f'inline; filename="{stored.key}.pdf"'
        response['X-Content-Type-Options'] = 'nosniff'
        response['Cache-Control'] = 'private, no-store'
        return response

    def put(self, request, key):
        if key not in FILE_KEYS:
            raise Http404
        language = get_language(request)
        upload = request.FILES.get('file')
        if not upload:
            return Response({'detail': ERRORS['missing'][language]}, status=400)
        if upload.size > MAX_FILE_BYTES:  # refuse before reading it into memory
            return Response({'detail': ERRORS['too_large'][language]}, status=400)
        try:
            stored = store_file(key, upload.read())
        except InvalidCurriculumFile as exc:
            return Response({'detail': ERRORS[exc.code][language]}, status=400)
        return Response({'key': stored.key, 'size': stored.byte_size})


def _save_topic(request, topic=None):
    language = get_language(request)
    serializer = IndependentTopicSerializer(topic, data=request.data, partial=topic is not None,
                                            context={'modules': _published_modules(language)})
    if not serializer.is_valid():
        field = next(iter(serializer.errors))
        return Response({'detail': TOPIC_ERRORS.get(field, TOPIC_ERROR)[language]}, status=400)
    serializer.save()
    return Response(serializer.data, status=200 if topic else 201)


class TopicCreateView(APIView):
    """POST /api/curriculum/topics/ (teacher) — added at the end of its semester."""

    permission_classes = [IsTeacher]

    def post(self, request):
        return _save_topic(request)


class TopicView(APIView):
    """PATCH / DELETE /api/curriculum/topics/<id>/ (teacher)."""

    permission_classes = [IsTeacher]

    def patch(self, request, pk):
        return _save_topic(request, get_object_or_404(IndependentTopic, pk=pk))

    def delete(self, request, pk):
        get_object_or_404(IndependentTopic, pk=pk).delete()
        return Response(status=204)


class StudentTopicsView(APIView):
    """
    GET /api/curriculum/independent/ (student) — topics only, never the syllabus.

    `module_key` is set when the covering module is open to students; any other
    topic is shown under its subject's cluster instead, so none gets lost.
    """

    permission_classes = [IsStudent, HasCompletedProfile, IsDevelopmentEnabled]

    def get(self, request):
        language = get_language(request)
        modules = _published_modules(language)
        rows = []
        for topic in IndependentTopic.objects.all():
            subject, module = SUBJECTS_BY_KEY[topic.subject], modules.get(topic.module_key)
            rows.append({
                'id': topic.pk,
                'title': (topic.title_ru or topic.title_uz) if language == 'ru' else topic.title_uz,
                'content_language': 'ru' if language == 'ru' and topic.title_ru else 'uz',
                'subject': subject['title'][language],
                'semester': topic.semester,
                'hours': topic.hours,
                'module_key': module['key'] if module else None,
                'cluster': module['cluster'] if module else subject['cluster'],
            })
        return Response(rows)
