from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django_filters.views import FilterView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, get_object_or_404, render
from django.contrib.auth.models import User, Group
from django.contrib import messages
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator
from django.utils.translation import gettext as _
from django.core.cache import cache

from .models import Post, Category, Author
from .forms import PostForm
from .filters import PostFilter

# ---------------- Главная страница ----------------
@cache_page(60)  # кэш 1 минута
def home(request):
    latest_posts = Post.objects.filter(post_type='news').order_by('-created_at')[:10]
    categories = Category.objects.all()
    return render(request, 'news/home.html', {'latest_posts': latest_posts, 'categories': categories})


# ---------------- Список новостей ----------------
@method_decorator(cache_page(5*60), name='dispatch')  # кэш 5 минут
class NewsList(ListView):
    model = Post
    template_name = 'news/news_list.html'
    context_object_name = 'news_list'
    paginate_by = 10

    def get_queryset(self):
        return Post.objects.filter(post_type='news').order_by('-created_at')


# ---------------- Детальная новость ----------------
@method_decorator(cache_page(5*60), name='dispatch')
class NewsDetail(DetailView):
    model = Post
    template_name = 'news/news_detail.html'
    context_object_name = 'news'


# ---------------- Поиск ----------------
@method_decorator(cache_page(5*60), name='dispatch')
class SearchView(FilterView):
    model = Post
    template_name = 'news/search.html'
    context_object_name = 'news_list'
    paginate_by = 10
    filterset_class = PostFilter

    def get_queryset(self):
        return super().get_queryset().filter(post_type='news').order_by('-created_at')


# ---------------- CRUD Новости ----------------
class NewsCreate(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'news.add_post'
    form_class = PostForm
    model = Post
    template_name = 'news/post_form.html'

    def form_valid(self, form):
        post = form.save(commit=False)
        post.post_type = 'news'
        post.author = Author.objects.get(user=self.request.user)
        post.save()
        form.save_m2m()
        self._notify_subscribers(post)
        cache.delete(f'post_{post.id}')  # очистка кэша при создании
        return super().form_valid(form)


class NewsEdit(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'news.change_post'
    form_class = PostForm
    model = Post
    template_name = 'news/post_form.html'

    def form_valid(self, form):
        post = form.save()
        cache.delete(f'post_{post.id}')  # очистка кэша при изменении
        return super().form_valid(form)


class NewsDelete(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'news.delete_post'
    model = Post
    template_name = 'news/post_confirm_delete.html'
    success_url = reverse_lazy('news_list')


# ---------------- CRUD Статьи ----------------
class ArticleCreate(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'news.add_post'
    form_class = PostForm
    model = Post
    template_name = 'news/post_form.html'

    def form_valid(self, form):
        post = form.save(commit=False)
        post.post_type = 'article'
        post.author = Author.objects.get(user=self.request.user)
        post.save()
        form.save_m2m()
        self._notify_subscribers(post)
        cache.delete(f'post_{post.id}')
        return super().form_valid(form)


class ArticleEdit(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'news.change_post'
    form_class = PostForm
    model = Post
    template_name = 'news/post_form.html'

    def form_valid(self, form):
        post = form.save()
        cache.delete(f'post_{post.id}')
        return super().form_valid(form)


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
    if not hasattr(request.user, 'author'):
        Author.objects.create(user=request.user)
    messages.success(request, _('Вы стали автором.'))
    return redirect('news_list')


# ---------------- Подписка на категорию ----------------
@login_required
def subscribe_to_category(request, pk):
    category = get_object_or_404(Category, pk=pk)
    user = request.user
    if user in category.subscribers.all():
        category.subscribers.remove(user)
        messages.info(
            request,
            _('Вы отписались от категории "%(category)s"') % {'category': category.name}
        )
    else:
        category.subscribers.add(user)
        messages.success(
            request,
            _('Вы подписались на категорию "%(category)s"') % {'category': category.name}
        )
    return redirect(request.META.get('HTTP_REFERER', '/'))


# ---------------- Отправка письма подписчикам ----------------
def _notify_subscribers(post):
    categories = post.categories.all()
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@example.com')

    for category in categories:
        for subscriber in category.subscribers.all():
            try:
                subject = post.title
                text_content = _('Здравствуй, %(username)s!\nНовая статья: %(title)s\n%(preview)s...') % {
                    'username': subscriber.username,
                    'title': post.title,
                    'preview': post.text[:50]
                }
                html_content = render_to_string('news/email_new_post.html', {
                    'post': post,
                    'subscriber': subscriber,
                    'post_url': settings.SITE_URL + post.get_absolute_url()
                })
                msg = EmailMultiAlternatives(subject, text_content, from_email, [subscriber.email])
                msg.attach_alternative(html_content, "text/html")
                msg.send()
            except Exception:
                continue
