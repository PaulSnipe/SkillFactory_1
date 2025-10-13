from django.contrib.auth.models import User, Group, Permission
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from .models import Post


# Создание групп и прав (один раз при старте)
def create_groups_and_permissions():
    # Группа common
    common_group, created = Group.objects.get_or_create(name='common')

    # Группа authors
    authors_group, created = Group.objects.get_or_create(name='authors')

    # Права для authors на модель Post
    content_type = ContentType.objects.get_for_model(Post)
    permissions = ['add_post', 'change_post']
    for perm_name in permissions:
        perm, created = Permission.objects.get_or_create(codename=perm_name,
                                                         name=f'Can {perm_name.replace("_", " ")}',
                                                         content_type=content_type)
        authors_group.permissions.add(perm)


# Вызываем один раз при старте
create_groups_and_permissions()


# Автоматическое добавление нового пользователя в группу common
@receiver(post_save, sender=User)
def add_user_to_common(sender, instance, created, **kwargs):
    if created:
        common_group = Group.objects.get(name='common')
        instance.groups.add(common_group)
