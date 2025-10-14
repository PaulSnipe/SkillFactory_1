from django.contrib import admin
from .models import Post, Category, Author, PostCategory, Comment

# -------- PostAdmin --------
@admin.register(Post)

class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'post_type', 'author', 'created_at')
    list_filter = ('post_type', 'categories')
    search_fields = ('title', 'text')
    # filter_horizontal = ('categories',)  <- убираем, т.к. используется through


# -------- CategoryAdmin --------
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    filter_horizontal = ('subscribers',)  # чтобы удобно выбирать подписчиков

# -------- AuthorAdmin --------
@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('user', 'rating')

# -------- CommentAdmin --------
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'post', 'created_at', 'rating')

# -------- PostCategoryAdmin --------
@admin.register(PostCategory)
class PostCategoryAdmin(admin.ModelAdmin):
    list_display = ('post', 'category')
