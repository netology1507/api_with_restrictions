from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError


class AdvertisementStatusChoices(models.TextChoices):
    """Статусы объявления."""
    OPEN = "OPEN", "Открыто"
    CLOSED = "CLOSED", "Закрыто"
    DRAFT = "DRAFT", "Черновик"

    @classmethod
    def get_visible_statuses(cls):
        return [cls.OPEN, cls.CLOSED]


class Advertisement(models.Model):
    """Объявление."""

    title = models.CharField(max_length=255)
    description = models.TextField(default='')
    status = models.CharField(
        max_length=10,
        choices=AdvertisementStatusChoices.choices,
        default=AdvertisementStatusChoices.DRAFT
    )

    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='advertisements'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        """
        Валидация на уровне модели.
        Проверяет, что у пользователя не более 10 открытых объявлений.
        Вызывается автоматически при .full_clean() и при сохранении через админку.
        """
        if self.status == AdvertisementStatusChoices.OPEN:
            # Подсчитываем количество открытых объявлений у создателя,
            # исключая текущее объявление (если оно уже существует).
            open_ads_count = Advertisement.objects.filter(
                creator=self.creator,
                status=AdvertisementStatusChoices.OPEN
            ).exclude(id=self.id).count()

            if open_ads_count >= 10:
                raise ValidationError(
                    {'status': 'У пользователя не может быть больше 10 открытых объявлений.'}
                )

    def save(self, *args, **kwargs):
        """
        Переопределяем метод save, чтобы гарантировать вызов валидации (full_clean)
        перед сохранением объекта в базу данных.
        """
        self.full_clean()
        super().save(*args, **kwargs)


# --- НОВЫЙ КОД: Модель для избранного ---
class Favorite(models.Model):
    """
    Модель для связи пользователя с избранными объявлениями.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favorites'
    )
    advertisement = models.ForeignKey(
        Advertisement,
        on_delete=models.CASCADE,
        related_name='favorites'
    )

    class Meta:
        # Гарантирует уникальность пары пользователь-объявление
        unique_together = ('user', 'advertisement')

    def __str__(self):
        return f"{self.user.username} - {self.advertisement.title}"