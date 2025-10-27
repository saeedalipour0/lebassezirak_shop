from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """گرفتن مقدار از دیکشنری با کلید"""
    return dictionary.get(key, '')