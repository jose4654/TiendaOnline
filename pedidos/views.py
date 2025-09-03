from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from decimal import Decimal
from .models import Pedido, DetallePedido
from productos.models import Producto

@login_required
def ver_carrito(request):
    carrito = request.session.get('carrito', {})
    total = 0
    productos_carrito = []
    
    for producto_id, datos in carrito.items():
        subtotal = Decimal(datos['precio']) * datos['cantidad']
        total += subtotal
        productos_carrito.append({
            'id': producto_id,
            'nombre': datos['nombre'],
            'precio': Decimal(datos['precio']),
            'cantidad': datos['cantidad'],
            'subtotal': subtotal,
            'imagen_url': datos['imagen_url']
        })
    
    context = {
        'productos_carrito': productos_carrito,
        'total': total
    }
    return render(request, 'pedidos/carrito.html', context)

@login_required
def eliminar_del_carrito(request, producto_id):
    carrito = request.session.get('carrito', {})
    if str(producto_id) in carrito:
        del carrito[str(producto_id)]
        request.session['carrito'] = carrito
        messages.success(request, 'Producto eliminado del carrito')
    return redirect('ver_carrito')

@login_required
def checkout(request):
    carrito = request.session.get('carrito', {})
    if not carrito:
        messages.error(request, 'Tu carrito está vacío')
        return redirect('lista_productos')
    
    if request.method == 'POST':
        direccion = request.POST.get('direccion')
        telefono = request.POST.get('telefono')
        
        if not direccion or not telefono:
            messages.error(request, 'Por favor completa todos los campos')
            return render(request, 'pedidos/checkout.html')
        
        try:
            with transaction.atomic():
                # Calcular total
                total = 0
                for datos in carrito.values():
                    total += Decimal(datos['precio']) * datos['cantidad']
                
                # Crear pedido
                pedido = Pedido.objects.create(
                    usuario=request.user,
                    total=total,
                    direccion_envio=direccion,
                    telefono=telefono
                )
                
                # Crear detalles del pedido
                for producto_id, datos in carrito.items():
                    producto = Producto.objects.get(id=producto_id)
                    DetallePedido.objects.create(
                        pedido=pedido,
                        producto=producto,
                        cantidad=datos['cantidad'],
                        precio_unitario=Decimal(datos['precio'])
                    )
                
                # Limpiar carrito
                request.session['carrito'] = {}
                messages.success(request, f'Pedido #{pedido.id} creado exitosamente')
                return redirect('mis_pedidos')
                
        except Exception as e:
            messages.error(request, 'Error al procesar el pedido')
    
    # Calcular total para mostrar en checkout
    total = 0
    for datos in carrito.values():
        total += Decimal(datos['precio']) * datos['cantidad']
    
    return render(request, 'pedidos/checkout.html', {'total': total})

@login_required
def mis_pedidos(request):
    pedidos = Pedido.objects.filter(usuario=request.user)
    return render(request, 'pedidos/mis_pedidos.html', {'pedidos': pedidos})
