"""
Custom template filters for the Todo app
"""
from django import template

register = template.Library()

@register.filter
def split(value, delimiter=','):
    """
    Split a string by delimiter and return a list
    Usage: {{ string|split:"," }}
    """
    if not value:
        return []
    return [item.strip() for item in str(value).split(delimiter) if item.strip()]

@register.filter
def multiply(value, arg):
    """
    Multiply two values
    Usage: {{ number|multiply:0.5 }}
    """
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0

@register.filter
def duration_hours(minutes):
    """
    Convert minutes to hours with 1 decimal place
    Usage: {{ minutes|duration_hours }}
    """
    try:
        return round(float(minutes) / 60, 1)
    except (ValueError, TypeError):
        return 0
