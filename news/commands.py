# shell_commands.py
from django.contrib.auth.models import User
from news.models import Author, Category, Post, Comment

# 1. Создание пользователей
u1 = User.objects.create_user('user1')
u2 = User.objects.create_user('user2')

# 2. Создание авторов
a1 = Author.objects.create(user=u1)
a2 = Author.objects.create(user=u2)

# 3. Создание категорий
c1 = Category.objects.create(name='Бокс')
c2 = Category.objects.create(name='Выборы')
c3 = Category.objects.create(name='Техника')
c4 = Category.objects.create(name='Космос')

# 4. Создание статей и новости
p1 = Post.objects.create(author=a1, post_type='article', title='Большая статья', text='Текст статьи 1...')
p2 = Post.objects.create(author=a2, post_type='article', title='Ещё статья', text='Текст статьи 2...')
p3 = Post.objects.create(author=a1, post_type='news', title='Свежая новость', text='Текст новости...')

# 5. Присвоение категорий
p1.categories.add(c1, c2)  # статья с 2 категориями
p2.categories.add(c3)
p3.categories.add(c1, c4)  # новость с 2 категориями

# 6. Создание комментариев
Comment.objects.create(post=p1, user=u2, text='Превосходная статья!')
Comment.objects.create(post=p2, user=u1, text='Интересная статья!')
Comment.objects.create(post=p3, user=u1, text='Горячая новость!')
Comment.objects.create(post=p3, user=u2, text='Спасибо за новость!')

# 7. Применение like() и dislike()
p1.like()
p2.dislike()
p3.like()
p3.like()

# Применяем лайки/дизлайки к комментариям
for comment in Comment.objects.all():
    comment.like()

# 8. Обновление рейтингов авторов
a1.update_rating()
a2.update_rating()

# 9. Вывод username и рейтинга лучшего пользователя
best_user = Author.objects.order_by('-rating').first()
print(best_user.user.username, best_user.rating)

# 10. Вывод даты, username автора, рейтинга, заголовка и превью лучшей статьи
best_post = Post.objects.order_by('-rating').first()
print(best_post.created_at, best_post.author.user.username, best_post.rating, best_post.title, best_post.preview())

# 11. Вывод всех комментариев к лучшей статье
for comment in best_post.comment_set.all():
    print(comment.created_at, comment.user.username, comment.rating, comment.text)
