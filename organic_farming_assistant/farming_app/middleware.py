from django.utils import translation

from .i18n import SUPPORTED_LANGUAGES


class LanguagePreferenceMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        language = request.session.get('language')
        if language not in SUPPORTED_LANGUAGES:
            language = request.COOKIES.get('preferred_language', 'en')
        if language not in SUPPORTED_LANGUAGES:
            language = 'en'

        request.LANGUAGE_CODE = language
        translation.activate(language)
        response = self.get_response(request)
        response.headers.setdefault('Content-Language', language)
        translation.deactivate()
        return response
