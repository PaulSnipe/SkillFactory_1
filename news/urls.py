from django.urls import path
from django.conf.urls.i18n import set_language
from . import views
from .views import (
    NewsList, NewsDetail, SearchView,
    NewsCreate, NewsEdit, ArticleCreate, ArticleEdit, ArticleDelete
)

urlpatterns = [
    # Главные страницы
    path('', NewsList.as_view(), name='news_list'),
    path('<int:pk>/', NewsDetail.as_view(), name='news_detail'),
    path('search/', SearchView.as_view(), name='news_search'),

    # CRUD для новостей
    path('create/', NewsCreate.as_view(), name='news_create'),
    path('<int:pk>/edit/', NewsEdit.as_view(), name='news_edit'),
    # path('<int:pk>/delete/', NewsDelete.as_view(), name='news_delete'),  # раскомментируй, если NewsDelete есть

    # CRUD для статей
    path('articles/create/', ArticleCreate.as_view(), name='article_create'),
    path('articles/<int:pk>/edit/', ArticleEdit.as_view(), name='article_edit'),
    path('articles/<int:pk>/delete/', ArticleDelete.as_view(), name='article_delete'),

    # Подписка и авторство
    path('become_author/', views.become_author, name='become_author'),
    path('categories/<int:pk>/subscribe/', views.subscribe_to_category, name='subscribe_to_category'),

    # Переключение языка
    path('i18n/setlang/', set_language, name='set_language'),
]
