from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django_filters.views import FilterView
from django.urls import reverse_lazy
from .models import Post
from .filters import PostFilter
from .forms import PostForm


# -------- Список новостей (главная страница) --------
class NewsList(ListView):
    model = Post
    template_name = 'news/news_list.html'
    context_object_name = 'news_list'
    paginate_by = 10

    def get_queryset(self):
        # Только новости, сортировка от новых к старым
        return Post.objects.filter(post_type='N').order_by('-created_at')


# -------- Детальная страница новости --------
class NewsDetail(DetailView):
    model = Post
    template_name = 'news/news_detail.html'
    context_object_name = 'news'


# -------- Поиск новостей (название, автор, дата) --------
class SearchView(FilterView, ListView):
    model = Post
    template_name = 'news/search.html'
    context_object_name = 'news_list'
    paginate_by = 10
    filterset_class = PostFilter

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(post_type='N').order_by('-created_at')


# -------- CRUD для Новостей --------
class NewsCreate(CreateView):
    form_class = PostForm
    model = Post
    template_name = 'news/post_form.html'

    def form_valid(self, form):
        post = form.save(commit=False)
        post.post_type = 'N'  # новость
        return super().form_valid(form)


class NewsEdit(UpdateView):
    form_class = PostForm
    model = Post
    template_name = 'news/post_form.html'


class NewsDelete(DeleteView):
    model = Post
    template_name = 'news/post_confirm_delete.html'
    success_url = reverse_lazy('news_list')


# -------- CRUD для Статей --------
class ArticleCreate(CreateView):
    form_class = PostForm
    model = Post
    template_name = 'news/post_form.html'

    def form_valid(self, form):
        post = form.save(commit=False)
        post.post_type = 'A'  # статья
        return super().form_valid(form)


class ArticleEdit(UpdateView):
    form_class = PostForm
    model = Post
    template_name = 'news/post_form.html'


class ArticleDelete(DeleteView):
    model = Post
    template_name = 'news/post_confirm_delete.html'
    success_url = reverse_lazy('news_list')
