from django import template

register = template.Library()


@register.filter(name="replace")
def replace(value, arg):
    """
    Replace occurrences of `arg` with a space.
    Usage: {{ value|replace:"_" }}
    """
    return str(value).replace(arg, " ")
