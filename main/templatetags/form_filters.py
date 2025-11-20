from django import template

register = template.Library()

@register.filter
def add_class(value, arg):
    """Add CSS class to form field widget"""
    if hasattr(value, 'as_widget'):
        return value.as_widget(attrs={'class': arg})
    return value

@register.filter
def split(value, arg):
    """Split string by delimiter"""
    return value.split(arg) if value else []

@register.filter
def strip(value):
    """Strip whitespace from string"""
    return value.strip() if value else ""

@register.filter
def mul(value, arg):
    """Multiply value by arg"""
    try:
        return int(value) * int(arg)
    except (ValueError, TypeError):
        return 0

@register.filter
def div(value, arg):
    """Divide value by arg"""
    try:
        return int(value) // int(arg)
    except (ValueError, TypeError, ZeroDivisionError):
        return 0