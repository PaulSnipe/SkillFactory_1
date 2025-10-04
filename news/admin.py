from django.contrib import admin
from .models import Post

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    exclude = ('post_type',)  # скрываем поле

    def save_model(self, request, obj, form, change):
        if not obj.post_type:
            obj.post_type = 'N'  # автоматически новости
        super().save_model(request, obj, form, change)
