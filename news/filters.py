import django_filters
from django import forms
from .models import Post

class PostFilter(django_filters.FilterSet):
    title = django_filters.CharFilter(
        field_name='title',
        lookup_expr='icontains',
        label='Название'
    )
    author = django_filters.CharFilter(
        field_name='author__user__username',   # путь: Post -> Author -> User.username
        lookup_expr='icontains',
        label='Автор (username)'
    )
    created_at = django_filters.DateFilter(
        field_name='created_at',
        lookup_expr='date',                    # сравниваем только дату части DateTimeField
        widget=forms.DateInput(attrs={'type': 'date'}),
        label='Дата публикации'
    )

    class Meta:
        model = Post
        fields = ['title', 'author', 'created_at']
