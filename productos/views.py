from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Producto

def lista_productos(request):
    productos = Producto.objects.filter(activo=True)
    return render(request, 'productos/lista_productos.html', {'productos': productos})

def detalle_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id, activo=True)
    return render(request, 'productos/detalle_producto.html', {'producto': producto})

@login_required
def agregar_al_carrito(request, producto_id):
    if request.method == 'POST':
        producto = get_object_or_404(Producto, id=producto_id)
        cantidad = int(request.POST.get('cantidad', 1))
        
        # Obtener carrito de la sesión
        carrito = request.session.get('carrito', {})
        
        # Agregar producto al carrito
        if str(producto_id) in carrito:
            carrito[str(producto_id)]['cantidad'] += cantidad
        else:
            carrito[str(producto_id)] = {
                'nombre': producto.nombre,
                'precio': str(producto.precio),
                'cantidad': cantidad,
                'imagen_url': producto.imagen_url
            }
        
        request.session['carrito'] = carrito
        messages.success(request, f'{producto.nombre} agregado al carrito')
        
        return JsonResponse({'success': True, 'mensaje': 'Producto agregado al carrito'})
    
    return JsonResponse({'success': False, 'mensaje': 'Método no permitido'})
