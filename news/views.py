from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django_filters.views import FilterView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User, Group
from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings

from .models import Post, Category
from .filters import PostFilter
from .forms import PostForm

# ---------------- Главная страница (список новостей) ----------------
class NewsList(ListView):
    model = Post
    template_name = 'news/news_list.html'
    context_object_name = 'news_list'
    paginate_by = 10

    def get_queryset(self):
        return Post.objects.filter(post_type='news').order_by('-created_at')

# ---------------- Детальная страница новости ----------------
class NewsDetail(DetailView):
    model = Post
    template_name = 'news/news_detail.html'
    context_object_name = 'news'

# ---------------- Поиск новостей ----------------
class SearchView(FilterView):
    model = Post
    template_name = 'news/search.html'
    context_object_name = 'news_list'
    paginate_by = 10
    filterset_class = PostFilter

    def get_queryset(self):
        return super().get_queryset().filter(post_type='news').order_by('-created_at')

# ---------------- CRUD для новостей ----------------
class NewsCreate(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'news.add_post'
    form_class = PostForm
    model = Post
    template_name = 'news/post_form.html'

    def form_valid(self, form):
        post = form.save(commit=False)
        post.post_type = 'news'
        post.author = self.request.user
        post.save()
        form.save_m2m()
        self._notify_subscribers(post)
        return super().form_valid(form)

class NewsEdit(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'news.change_post'
    form_class = PostForm
    model = Post
    template_name = 'news/post_form.html'

class NewsDelete(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'news.delete_post'
    model = Post
    template_name = 'news/post_confirm_delete.html'
    success_url = reverse_lazy('news_list')

# ---------------- CRUD для статей ----------------
class ArticleCreate(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'news.add_post'
    form_class = PostForm
    model = Post
    template_name = 'news/post_form.html'

    def form_valid(self, form):
        post = form.save(commit=False)
        post.post_type = 'article'
        post.author = self.request.user
        post.save()
        form.save_m2m()
        self._notify_subscribers(post)
        return super().form_valid(form)

class ArticleEdit(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'news.change_post'
    form_class = PostForm
    model = Post
    template_name = 'news/post_form.html'

class ArticleDelete(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'news.delete_post'
    model = Post
    template_name = 'news/post_confirm_delete.html'
    success_url = reverse_lazy('news_list')

# ---------------- Редактирование профиля ----------------
class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    fields = ['first_name', 'last_name', 'email']
    template_name = 'profile_edit.html'
    success_url = reverse_lazy('news_list')

    def get_object(self, **kwargs):
        return self.request.user

# ---------------- Стать автором ----------------
@login_required
def become_author(request):
    authors_group, created = Group.objects.get_or_create(name='authors')
    request.user.groups.add(authors_group)
    messages.success(request, 'Вы стали автором.')
    return redirect('news_list')

# ---------------- Подписка на категорию ----------------
@login_required
def subscribe_to_category(request, pk):
    category = get_object_or_404(Category, pk=pk)
    user = request.user
    post_id = request.POST.get('post_id')  # hidden input с id новости

    if user in category.subscribers.all():
        messages.info(request, f'Вы уже подписаны на категорию "{category.name}"')
    else:
        category.subscribers.add(user)
        messages.success(request, f'Вы подписались на категорию "{category.name}"!')

    return redirect('news_detail', pk=post_id) if post_id else redirect('news_list')

# ---------------- Отправка письма подписчикам ----------------
def _notify_subscribers(self_or_post, post=None):
    if post is None:
        post = self_or_post

    categories = post.categories.all()
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@example.com')

    for category in categories:
        subscribers = category.subscribers.all()
        for subscriber in subscribers:
            try:
                subject = post.title
                text_content = (
                    f'Здравствуй, {subscriber.username}!\n'
                    f'Новая статья в твоём любимом разделе!\n'
                    f'{post.title}\n\n{post.text[:50]}...'
                )

                html_content = render_to_string(
                    'news/email_new_post.html',
                    {
                        'post': post,
                        'subscriber': subscriber,
                        'post_url': settings.SITE_URL + post.get_absolute_url()
                    }
                )

                msg = EmailMultiAlternatives(subject, text_content, from_email, [subscriber.email])
                msg.attach_alternative(html_content, "text/html")
                msg.send()
            except Exception:
                continue
