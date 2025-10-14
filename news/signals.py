from django.contrib.auth.models import User, Group, Permission
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from .models import Post
from allauth.account.signals import user_signed_up
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings


# Создание групп и прав
def create_groups_and_permissions():
    # Группа common
    common_group, _ = Group.objects.get_or_create(name='common')
    # Группа authors
    authors_group, _ = Group.objects.get_or_create(name='authors')

    # Права для authors на модель Post
    content_type = ContentType.objects.get_for_model(Post)
    permissions = ['add_post', 'change_post']
    for perm_name in permissions:
        perm, _ = Permission.objects.get_or_create(
            codename=perm_name,
            name=f'Can {perm_name.replace("_", " ")}',
            content_type=content_type
        )
        authors_group.permissions.add(perm)


# Автоматическое добавление нового пользователя в группу common
@receiver(post_save, sender=User)
def add_user_to_common(sender, instance, created, **kwargs):
    if created:
        common_group = Group.objects.get(name='common')
        instance.groups.add(common_group)


# Отправка приветственного письма при регистрации
@receiver(user_signed_up)
def send_welcome_email(request, user, **kwargs):
    subject = 'Добро пожаловать на News Portal!'
    html_content = render_to_string(
        'news/email_welcome.html',
        {'user': user, 'site_url': getattr(settings, 'SITE_URL', 'http://127.0.0.1:8000')}
    )
    text_content = f'Привет, {user.username}! Добро пожаловать на News Portal.'
    msg = EmailMultiAlternatives(subject, text_content, getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@example.com'), [user.email])
    msg.attach_alternative(html_content, "text/html")
    msg.send()
