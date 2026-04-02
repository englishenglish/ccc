from django import template

register = template.Library()

@register.filter(name='is_substring')
def is_substring(value, arg):
    """
    检查value是否是arg的子串。
    如果是，返回True；否则，返回False。
    """
    return arg in value