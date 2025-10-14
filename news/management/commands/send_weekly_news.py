from django.core.management.base import BaseCommand
from django.utils.timezone import now, timedelta
from news.models import Category
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings

class Command(BaseCommand):
    help = 'Send weekly newsletter to category subscribers'

    def handle(self, *args, **kwargs):
        last_week = now() - timedelta(days=7)
        categories = Category.objects.all()

        for category in categories:
            new_posts = category.post_set.filter(created_at__gte=last_week)
            if not new_posts.exists():
                continue
            for subscriber in category.subscribers.all():
                subject = f'Еженедельная подборка новостей: {category.name}'
                html_content = render_to_string(
                    'news/email_weekly.html',
                    {'subscriber': subscriber, 'posts': new_posts, 'site_url': settings.SITE_URL}
                )
                text_content = 'Список новых статей в вашей категории'
                msg = EmailMultiAlternatives(subject, text_content, settings.DEFAULT_FROM_EMAIL, [subscriber.email])
                msg.attach_alternative(html_content, "text/html")
                msg.send()
        self.stdout.write(self.style.SUCCESS('Weekly newsletters sent.'))
