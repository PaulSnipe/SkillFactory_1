from django.urls import path
from . import views
from .views import (
    NewsList, NewsDetail, SearchView,
    NewsCreate, NewsEdit, NewsDelete,
    ArticleCreate, ArticleEdit, ArticleDelete
)

urlpatterns = [
    # --- Новости ---
    path('', NewsList.as_view(), name='news_list'),                # список новостей
    path('<int:pk>/', NewsDetail.as_view(), name='news_detail'),   # детальная страница
    path('search/', SearchView.as_view(), name='news_search'),     # поиск
    path('create/', NewsCreate.as_view(), name='news_create'),     # создание новости
    path('<int:pk>/edit/', NewsEdit.as_view(), name='news_edit'),  # редактирование новости
    path('<int:pk>/delete/', NewsDelete.as_view(), name='news_delete'),  # удаление новости

    # --- Статьи ---
    path('articles/create/', ArticleCreate.as_view(), name='article_create'),
    path('articles/<int:pk>/edit/', ArticleEdit.as_view(), name='article_edit'),
    path('articles/<int:pk>/delete/', ArticleDelete.as_view(), name='article_delete'),
    path('become_author/', views.become_author, name='become_author'),
    path('categories/<int:pk>/subscribe/', views.subscribe_to_category, name='subscribe_to_category'),
]
