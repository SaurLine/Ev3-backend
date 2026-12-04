from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Videojuego, Genero
from .forms import VideojuegoForm, GeneroForm



ORDENES_PERMITIDOS = {
    'recientes': '-id',
    'titulo_asc': 'titulo',
    'titulo_desc': '-titulo',
    'precio_asc': 'precio',
    'precio_desc': '-precio',
}


def catalogo_view(request):
    genero_id = request.GET.get('genero', '').strip()
    query = request.GET.get('q', '').strip()
    orden = request.GET.get('orden', 'recientes').strip()
    page_number = request.GET.get('page')

    generos = Genero.objects.all()
    juegos = Videojuego.objects.filter(activo=True).select_related('genero')

    genero_seleccionado = None
    if genero_id.isdigit():
        genero_seleccionado = int(genero_id)
        juegos = juegos.filter(genero__id=genero_seleccionado)

    if query:
        juegos = juegos.filter(
            Q(titulo__icontains=query)
            | Q(descripcion__icontains=query)
            | Q(genero__nombre__icontains=query)
        )

    campo_orden = ORDENES_PERMITIDOS.get(orden, ORDENES_PERMITIDOS['recientes'])
    juegos = juegos.order_by(campo_orden, 'id')

    paginator = Paginator(juegos, 4)  
    page_obj = paginator.get_page(page_number)

    query_params = request.GET.copy()
    query_params.pop('page', None)
    querystring_sin_page = query_params.urlencode()

    context = {
        'juegos': page_obj.object_list,
        'page_obj': page_obj,
        'paginator': paginator,
        'generos': generos,
        'genero_seleccionado': genero_seleccionado,
        'query': query,
        'orden_actual': orden if orden in ORDENES_PERMITIDOS else 'recientes',
        'querystring_sin_page': querystring_sin_page,
    }
    return render(request, 'juegos/catalogo.html', context)


def detalle_juego_view(request, slug=None, pk=None):
    """
    Muestra la información detallada de un videojuego.
    Soporta la búsqueda tanto por slug como por id (pk).
    """
    if slug:
        juego = get_object_or_404(Videojuego, slug=slug, activo=True)
    else:
        juego = get_object_or_404(Videojuego, pk=pk, activo=True)
        
    return render(request, 'juegos/detalle_juego.html', {'juego': juego})

def es_admin(user):
    """Verifica si el usuario tiene privilegios de administrador."""
    if user.is_authenticated:
        if user.is_staff or user.is_superuser:
            return True
        if hasattr(user, 'perfilusuario') and user.perfilusuario.rol == 'Admin':
            return True
    return False


@login_required
@user_passes_test(es_admin, login_url='inicio')
def crear_juego_view(request):
    if request.method == 'POST':
        form = VideojuegoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "¡Videojuego creado con éxito!")
            return redirect('catalogo')
    else:
        form = VideojuegoForm()
    return render(request, 'juegos/form_juego.html', {'form': form, 'accion': 'Crear'})

@login_required
@user_passes_test(es_admin, login_url='inicio')
def editar_juego_view(request, pk):
    juego = get_object_or_404(Videojuego, pk=pk)
    if request.method == 'POST':
        form = VideojuegoForm(request.POST, request.FILES, instance=juego)
        if form.is_valid():
            form.save()
            messages.success(request, "¡Videojuego actualizado con éxito!")
            return redirect('catalogo')
    else:
        form = VideojuegoForm(instance=juego)
    return render(request, 'juegos/form_juego.html', {'form': form, 'accion': 'Editar'})

@login_required
@user_passes_test(es_admin, login_url='inicio')
def eliminar_juego_view(request, pk):
    juego = get_object_or_404(Videojuego, pk=pk)
    if request.method == 'POST':
        juego.delete()
        messages.success(request, "¡Videojuego eliminado correctamente!")
        return redirect('catalogo')
    return render(request, 'juegos/eliminar_juego.html', {'juego': juego})


@login_required
@user_passes_test(es_admin, login_url='inicio')
def crear_genero_view(request):
    if request.method == 'POST':
        form = GeneroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "¡Género creado con éxito!")
            return redirect('catalogo')
    else:
        form = GeneroForm()
    return render(request, 'juegos/form_genero.html', {'form': form})


def api_generos_frontend_view(request):
    return render(request, 'juegos/api_generos.html')