from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User

# Импортируем модель Token из DRF
from rest_framework.authtoken.models import Token

# --- Правильный способ добавить колонку с токеном ---

# 1. Создаем новый класс, который наследует стандартный UserAdmin
class UserAdmin(BaseUserAdmin):
    # 2. Определяем метод для получения токена
    def token_key(self, obj):
        # Получаем или создаем токен для пользователя
        token, created = Token.objects.get_or_create(user=obj)
        return token.key

    # 3. Задаем имя для колонки в админ-панели
    token_key.short_description = 'API Token'

    # 4. Расширяем список отображаемых полей
    # Используем кортеж и оператор + для объединения, это безопаснее
    list_display = BaseUserAdmin.list_display + ('token_key',)


# --- Код для моделей Advertisement и Favorite (остался без изменений) ---

# Импортируем модели через метод get_model, чтобы избежать циклического импорта.
Advertisement = apps.get_model('advertisements', 'Advertisement')
Favorite = apps.get_model('advertisements', 'Favorite')

@admin.register(Advertisement)
class AdvertisementAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'creator', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('title', 'description', 'creator__username')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'description', 'creator')
        }),
        ('Статус и время', {
            'fields': ('status', 'created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'advertisement')
    list_display_links = ('user', 'advertisement')


# --- Регистрация нового UserAdmin ---

# Сначала убираем стандартную регистрацию модели User
admin.site.unregister(User)
# А потом регистрируем ее заново с нашим новым, улучшенным классом UserAdmin
admin.site.register(User, UserAdmin)