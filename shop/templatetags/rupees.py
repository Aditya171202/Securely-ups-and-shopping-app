from django import template

register = template.Library()

@register.filter
def rupees(value):
    try:
        return f"{value / 100:.2f}"
    except:
        return value
