from django import template

register = template.Library()

# Список "плохих слов"
BAD_WORDS = ['плохая', 'ругательство', 'test']  # добавление плохих слов

@register.filter()
def censor(value):
    for word in BAD_WORDS:
        value = value.replace(word, '*' * len(word))
    return value
