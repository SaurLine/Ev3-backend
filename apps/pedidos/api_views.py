from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from .models import Pedido, ItemPedido
from .serializers import PedidoSerializer, ItemPedidoSerializer


class PedidoViewSet(viewsets.ModelViewSet):
    queryset = Pedido.objects.select_related('usuario').prefetch_related('items__juego').all().order_by('-creado')
    serializer_class = PedidoSerializer
    permission_classes = [AllowAny]


class ItemPedidoViewSet(viewsets.ModelViewSet):
    queryset = ItemPedido.objects.select_related('pedido', 'juego').all().order_by('id')
    serializer_class = ItemPedidoSerializer
    permission_classes = [AllowAny]