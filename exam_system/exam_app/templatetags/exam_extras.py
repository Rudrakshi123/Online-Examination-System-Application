# exam/templatetags/exam_extras.py

from django import template

register = template.Library()

@register.filter
def get_option(question, opt_number):
    return getattr(question, f'option{opt_number}')
# exam_app/templatetags/exam_extras.py

from django import template

register = template.Library()

@register.filter
def get_option(question, option_number):
    return getattr(question, f'option{option_number}', '')
