from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import GeneroViewSet, VideojuegoViewSet

router = DefaultRouter()
router.register(r'generos', GeneroViewSet, basename='api-genero')
router.register(r'videojuegos', VideojuegoViewSet, basename='api-videojuego')

urlpatterns = [
    path('', include(router.urls)),
]