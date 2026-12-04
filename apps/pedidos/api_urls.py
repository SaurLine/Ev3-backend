from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import PedidoViewSet, ItemPedidoViewSet

router = DefaultRouter()
router.register(r'pedidos', PedidoViewSet, basename='api-pedido')
router.register(r'items-pedido', ItemPedidoViewSet, basename='api-item-pedido')

urlpatterns = [
    path('', include(router.urls)),
]