from celery import shared_task
from django.core.mail import send_mail
from .models import Post
from datetime import datetime, timedelta


@shared_task
def send_new_post_email(post_id):
    post = Post.objects.get(id=post_id)
    subject = f"Новая новость: {post.title}"
    message = post.text

    # Берём всех подписчиков из всех категорий поста
    recipients = []
    for category in post.categories.all():
        recipients += [user.email for user in category.subscribers.all()]

    # Убираем дубликаты (если человек подписан на несколько категорий)
    recipients = list(set(recipients))

    if recipients:
        send_mail(subject, message, 'from@example.com', recipients)


@shared_task
def send_weekly_news():
    last_week = datetime.now() - timedelta(days=7)
    posts = Post.objects.filter(created_at__gte=last_week)

    # Берём все категории, по которым есть свежие посты
    for category in {cat for post in posts for cat in post.categories.all()}:
        category_posts = posts.filter(categories=category)
        recipients = [user.email for user in category.subscribers.all()]

        if recipients:
            message = "\n\n".join([f"{p.title}: {p.text[:100]}..." for p in category_posts])
            send_mail(
                subject="Еженедельная подборка новостей",
                message=message,
                from_email='from@example.com',
                recipient_list=recipients
            )
