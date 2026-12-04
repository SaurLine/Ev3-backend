from django.urls import path
from . import views

urlpatterns = [
    path('carrito/', views.ver_carrito_view, name='ver_carrito'),
    path('carrito/agregar/<int:juego_id>/', views.agregar_al_carrito_view, name='agregar_al_carrito'),
    path('carrito/eliminar/<int:juego_id>/', views.eliminar_item_carrito_view, name='eliminar_item_carrito'),
    path('pedido/finalizar/', views.finalizar_compra_view, name='finalizar_compra'),
    path('pedido/factura/<int:pedido_id>/', views.factura_pedido_view, name='factura_pedido'),
]