from django.db.models import Q
from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
from rest_framework.decorators import action

from advertisements.models import Advertisement
from advertisements.serializers import AdvertisementSerializer
from advertisements.filters import AdvertisementFilter


class AnonAdvertisementThrottle(AnonRateThrottle):
    """Лимит для неавторизованных пользователей: 10 запросов в минуту."""
    rate = '10/minute'

class UserAdvertisementThrottle(UserRateThrottle):
    """Лимит для авторизованных пользователей: 20 запросов в минуту."""
    rate = '20/minute'


class IsAuthorOrReadOnly(permissions.BasePermission):
    """
    Разрешает полный доступ администратору.
    Разрешает доступ на изменение (update, destroy) только автору объявления.
    Разрешает доступ на чтение (retrieve, list) всем.
    """
    def has_object_permission(self, request, view, obj):

        if request.method in permissions.SAFE_METHODS:
            return True

        return obj.creator == request.user or request.user.is_staff


class AdvertisementViewSet(viewsets.ModelViewSet):
    """ViewSet для управления объявлениями."""


    queryset = Advertisement.objects.all()


    serializer_class = AdvertisementSerializer


    filterset_class = AdvertisementFilter


    throttle_classes = [AnonAdvertisementThrottle, UserAdvertisementThrottle]

    def get_queryset(self):
        """
        Переопределяем QuerySet для фильтрации черновиков.
        Неавторизованные пользователи не видят черновики.
        Авторизованные видят свои черновики и все остальные объявления.
        """
        user = self.request.user

        queryset = Advertisement.objects.exclude(status=Advertisement.AdvertisementStatusChoices.DRAFT)

        if user.is_authenticated:

            user_drafts = Advertisement.objects.filter(creator=user, status=Advertisement.AdvertisementStatusChoices.DRAFT)
            queryset = queryset | user_drafts

        return queryset

    def get_permissions(self):
        """
        Мгновенно возвращает список прав доступа, которые применяются к ViewSet'у.
        """
        if self.action == 'create':

            permission_classes = [permissions.IsAuthenticated]
        elif self.action in ['update', 'partial_update', 'destroy']:
            permission_classes = [IsAuthorOrReadOnly]
        else:

            permission_classes = [permissions.AllowAny]

        return [permission() for permission in permission_classes]
