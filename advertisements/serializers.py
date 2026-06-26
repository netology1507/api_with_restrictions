from django.contrib.auth.models import User
from rest_framework import serializers

from advertisements.models import Advertisement


class UserSerializer(serializers.ModelSerializer):
    """Serializer для пользователя."""

    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name')


class AdvertisementSerializer(serializers.ModelSerializer):
    """Serializer для объявления."""

    creator = UserSerializer(read_only=True)

    class Meta:
        model = Advertisement
        fields = ('id', 'title', 'description', 'creator', 'status', 'created_at')
        read_only_fields = ('creator', 'created_at') # updated_at обычно тоже read-only

    def create(self, validated_data):
        """Метод для создания объявления. Автоматически устанавливает текущего пользователя как создателя."""
        validated_data["creator"] = self.context["request"].user
        return super().create(validated_data)

    def validate(self, data):
        """
        Метод для валидации. Вызывается при создании и обновлении объявления.
        Проверяет, что у пользователя не более 10 открытых объявлений.
        """

        user = self.context['request'].user


        if data.get('status') == Advertisement.AdvertisementStatusChoices.OPEN:


            current_ad = self.instance



            open_count = Advertisement.objects.filter(
                creator=user,
                status=Advertisement.AdvertisementStatusChoices.OPEN
            ).exclude(id=current_ad.id if current_ad else None).count()


            if open_count >= 10:
                raise serializers.ValidationError(
                    {'status': 'У пользователя не может быть больше 10 открытых объявлений.'}
                )

        return data