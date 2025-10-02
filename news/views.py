from django.shortcuts import render, get_object_or_404
from .models import Post

# Список всех новостей
def news_list(request):
    news = Post.objects.filter(post_type='N').order_by('-created_at')  # сортировка от новых к старым
    total_news = news.count()  # общее количество новостей
    return render(request, 'news/news_list.html', {'news_list': news, 'total_news': total_news})

# Конкретная новость по id
def news_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    return render(request, 'news/news_detail.html', {'post': post})