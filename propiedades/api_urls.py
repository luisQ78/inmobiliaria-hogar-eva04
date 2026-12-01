from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .api_auth import LoginAPIView, LogoutAPIView, RefreshAPIView, VerificarAPIView
from .api_views import PropiedadViewSet

router = DefaultRouter()
router.register("propiedades", PropiedadViewSet, basename="api-propiedad")

urlpatterns = [
    path("auth/login/", LoginAPIView.as_view(), name="api-login"),
    path("auth/refresh/", RefreshAPIView.as_view(), name="api-refresh"),
    path("auth/verify/", VerificarAPIView.as_view(), name="api-verify"),
    path("auth/logout/", LogoutAPIView.as_view(), name="api-logout"),
    path("", include(router.urls)),
]
