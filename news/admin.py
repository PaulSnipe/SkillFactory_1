from django.contrib import admin
from .models import Post, Category, Comment, Author

# Регистрируем модели в админке
admin.site.register(Post)
admin.site.register(Category)
admin.site.register(Comment)
admin.site.register(Author)
