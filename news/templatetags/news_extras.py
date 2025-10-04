from django import template

register = template.Library()

@register.filter()
def censor(value):
    # простая реализация: заменяем запрещённые слова на ****
    bad_words = ['плохое', 'нецензурное']  # список слов
    for word in bad_words:
        value = value.replace(word, '*' * len(word))
    return value
