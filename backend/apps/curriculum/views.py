from django.conf import settings
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework.parsers import MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdmin
from apps.development.models import DevelopmentModule
from apps.i18n import get_language

from .catalogue import FILE_KEYS, LECTURE_HOURS, SUBJECTS, lecture_key
from .models import MAX_FILE_BYTES, CurriculumFile, InvalidCurriculumFile, store_file

ERRORS = {
    'missing': {'uz': 'Fayl tanlanmagan.', 'ru': 'Файл не выбран.'},
    'not_pdf': {'uz': 'Faqat PDF fayl yuklash mumkin.', 'ru': 'Можно загрузить только файл PDF.'},
    'too_large': {'uz': 'Fayl hajmi 10 MB dan oshmasligi kerak.', 'ru': 'Размер файла не должен превышать 10 МБ.'},
}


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
    """GET /api/curriculum/ — syllabi, lecture topics, uploaded files and matching modules."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        language = get_language(request)
        sizes = dict(CurriculumFile.objects.values_list('key', 'byte_size'))
        modules = _published_modules(language)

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

        return Response([{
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
            } for semester in subject['semesters']],
            'methods': [{'title': title[language], 'module': modules[module]}
                        for title, module in subject['methods'] if module in modules],
        } for subject in SUBJECTS])


class CurriculumFileView(APIView):
    """GET (any signed-in user) / PUT multipart `file` (admin) /api/curriculum/files/<key>/."""

    parser_classes = [MultiPartParser]

    def get_permissions(self):
        return [IsAdmin()] if self.request.method == 'PUT' else [IsAuthenticated()]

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
