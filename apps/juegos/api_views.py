from rest_framework import viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from .models import Genero, Videojuego
from .serializers import GeneroSerializer, VideojuegoSerializer


class GeneroViewSet(viewsets.ModelViewSet):
    queryset = Genero.objects.all().order_by('nombre')
    serializer_class = GeneroSerializer
    permission_classes = [AllowAny]


class VideojuegoViewSet(viewsets.ModelViewSet):
    queryset = Videojuego.objects.select_related('genero').all().order_by('id')
    serializer_class = VideojuegoSerializer
    permission_classes = [AllowAny]