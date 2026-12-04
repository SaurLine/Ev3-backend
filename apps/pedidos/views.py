from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.juegos.models import Videojuego
from .models import ItemPedido, Pedido

SESSION_CARRITO_KEY = 'carrito'


def _obtener_carrito_session(request):
    carrito = request.session.get(SESSION_CARRITO_KEY)
    if not isinstance(carrito, dict):
        carrito = {}
        request.session[SESSION_CARRITO_KEY] = carrito
    return carrito


def _construir_resumen_carrito(carrito_dict):
    if not carrito_dict:
        return [], Decimal('0.00')

    ids_validos = [int(k) for k in carrito_dict.keys() if str(k).isdigit()]
    juegos = Videojuego.objects.filter(pk__in=ids_validos, activo=True).select_related('genero')
    juegos_por_id = {juego.pk: juego for juego in juegos}

    lineas = []
    total = Decimal('0.00')

    for clave_id, cant_raw in carrito_dict.items():
        if not str(clave_id).isdigit():
            continue
        juego = juegos_por_id.get(int(clave_id))
        if not juego:
            continue

        cantidad = max(1, int(cant_raw))
        subtotal = Decimal(str(juego.precio)) * cantidad
        total += subtotal
        lineas.append({
            'juego': juego,
            'cantidad': cantidad,
            'precio_unitario': juego.precio,
            'subtotal': subtotal,
        })

    return lineas, total


def ver_carrito_view(request):
    carrito = _obtener_carrito_session(request)
    lineas, total = _construir_resumen_carrito(carrito)
    return render(request, 'pedidos/carrito.html', {
        'items': lineas,
        'total': total,
    })


def agregar_al_carrito_view(request, juego_id):
    juego = get_object_or_404(Videojuego, pk=juego_id, activo=True)
    if juego.stock <= 0:
        messages.warning(request, "Este videojuego no tiene stock disponible.")
        return redirect('catalogo')

    carrito = _obtener_carrito_session(request)
    clave = str(juego.pk)
    cantidad_actual = int(carrito.get(clave, 0))

    if cantidad_actual + 1 > juego.stock:
        messages.warning(request, f"Solo hay {juego.stock} unidades disponibles de {juego.titulo}.")
        return redirect('ver_carrito')

    carrito[clave] = cantidad_actual + 1
    request.session.modified = True

    messages.success(request, f"Se agregó '{juego.titulo}' al carrito.")
    return redirect('ver_carrito')


def eliminar_item_carrito_view(request, juego_id):
    carrito = _obtener_carrito_session(request)
    clave = str(juego_id)
    if clave in carrito:
        del carrito[clave]
        request.session.modified = True
        messages.info(request, "Producto eliminado del carrito.")
    return redirect('ver_carrito')


@login_required
def finalizar_compra_view(request):
    carrito = _obtener_carrito_session(request)
    lineas, _ = _construir_resumen_carrito(carrito)

    if not lineas:
        messages.warning(request, "Tu carrito está vacío.")
        return redirect('catalogo')

    if request.method != 'POST':
        return redirect('ver_carrito')

    with transaction.atomic():
        juegos_bloqueados = {}
        for linea in lineas:
            juego = Videojuego.objects.select_for_update().get(pk=linea['juego'].pk)
            if not juego.activo or juego.stock < linea['cantidad']:
                messages.error(
                    request,
                    f"Stock insuficiente para '{juego.titulo}' (disponible: {juego.stock}).",
                )
                return redirect('ver_carrito')
            juegos_bloqueados[juego.pk] = juego

        pedido = Pedido.objects.create(
            usuario=request.user,
            completado=True,
        )

        for linea in lineas:
            juego = juegos_bloqueados[linea['juego'].pk]
            ItemPedido.objects.create(
                pedido=pedido,
                juego=juego,
                cantidad=linea['cantidad'],
            )
            Videojuego.objects.filter(pk=juego.pk).update(
                stock=F('stock') - linea['cantidad']
            )

        request.session.pop(SESSION_CARRITO_KEY, None)
        request.session.modified = True

    messages.success(request, "¡Compra realizada con éxito!")
    return redirect('factura_pedido', pedido_id=pedido.pk)


@login_required
def factura_pedido_view(request, pedido_id):
    pedido = get_object_or_404(
        Pedido.objects.prefetch_related('items__juego'),
        pk=pedido_id,
        usuario=request.user,
    )
    return render(request, 'pedidos/factura.html', {
        'pedido': pedido,
    })