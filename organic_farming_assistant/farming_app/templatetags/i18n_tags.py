from django import template

from farming_app.i18n import translate_message, translate_text

register = template.Library()


@register.simple_tag(takes_context=True)
def tr(context, text, **values):
    return translate_message(context.get('request'), text, **values)


@register.filter
def translate(text, request):
    return translate_text(request, str(text))
