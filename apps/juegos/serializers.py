from django.utils.text import slugify
from rest_framework import serializers
from .models import Genero, Videojuego


class GeneroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genero
        fields = ['id', 'nombre', 'slug']
        read_only_fields = ['slug']

    def _generar_slug_unico(self, nombre, instance=None):
        base_slug = slugify(nombre) or 'genero'
        slug = base_slug
        contador = 1

        qs = Genero.objects.filter(slug=slug)
        if instance:
            qs = qs.exclude(pk=instance.pk)

        while qs.exists():
            slug = f"{base_slug}-{contador}"
            contador += 1
            qs = Genero.objects.filter(slug=slug)
            if instance:
                qs = qs.exclude(pk=instance.pk)

        return slug

    def create(self, validated_data):
        validated_data['slug'] = self._generar_slug_unico(validated_data.get('nombre', ''))
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if 'nombre' in validated_data:
            validated_data['slug'] = self._generar_slug_unico(
                validated_data['nombre'], instance=instance
            )
        return super().update(instance, validated_data)


class VideojuegoSerializer(serializers.ModelSerializer):
    genero_nombre = serializers.CharField(source='genero.nombre', read_only=True)

    class Meta:
        model = Videojuego
        fields = [
            'id',
            'titulo',
            'slug',
            'descripcion',
            'genero',
            'genero_nombre',
            'plataforma',
            'precio',
            'stock',
            'activo',
            'imagen',
        ]
        read_only_fields = ['slug']

    def _generar_slug_unico(self, titulo, instance=None):
        base_slug = slugify(titulo) or 'videojuego'
        slug = base_slug
        contador = 1
        qs = Videojuego.objects.filter(slug=slug)
        if instance:
            qs = qs.exclude(pk=instance.pk)
        while qs.exists():
            slug = f"{base_slug}-{contador}"
            contador += 1
            qs = Videojuego.objects.filter(slug=slug)
            if instance:
                qs = qs.exclude(pk=instance.pk)
        return slug

    def create(self, validated_data):
        if 'slug' in Videojuego._meta._forward_fields_map:
            validated_data['slug'] = self._generar_slug_unico(validated_data.get('titulo', ''))
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if 'titulo' in validated_data and 'slug' in Videojuego._meta._forward_fields_map:
            validated_data['slug'] = self._generar_slug_unico(
                validated_data['titulo'], instance=instance
            )
        return super().update(instance, validated_data)