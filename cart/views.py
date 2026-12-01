from django.shortcuts import render
from django.contrib import messages
from django.shortcuts import render, get_object_or_404
from .cart import Cart
from food.models import Product
from django.http import JsonResponse

# Create your views here.
def cart_summary(request):
    cart = Cart(request) # get the items from Cart 
    cart_products = cart.get_prods()
    quantities = cart.get_quants()
   # cart_total() method from the cart object.
   #total price - stored in the variable totals.
    totals = cart.cart_total() 
    return render(request, "cart_summary.html", {"cart_products":cart_products, "quantities":quantities ,"totals":totals})

def cart_add(request):
    if request.method != 'POST' or request.POST.get('action') != 'post':
        return JsonResponse({'error': 'Invalid request.'}, status=400)
    cart = Cart(request) 
    try:
        product_id = int(request.POST.get('product_id', ''))
        product_qty = int(request.POST.get('product_qty', ''))
    except (TypeError, ValueError):
        return JsonResponse({'error': 'Invalid product or quantity.'}, status=400)
    if not 1 <= product_qty <= 99:
        return JsonResponse({'error': 'Quantity must be between 1 and 99.'}, status=400)
    product = get_object_or_404(Product, id=product_id)
    if int(cart.cart.get(str(product_id), 0)) + product_qty > 99:
        return JsonResponse({'error': 'A product is limited to 99 items per cart.'}, status=400)
    cart.add(product=product, quantity=product_qty)
    return JsonResponse({'qty': len(cart)})
    
def cart_update(request):
    if request.method != 'POST' or request.POST.get('action') != 'post':
        return JsonResponse({'error': 'Invalid request.'}, status=400)
    cart = Cart(request)
    try:
        product_id = int(request.POST.get('product_id', ''))
        product_qty = int(request.POST.get('product_qty', ''))
    except (TypeError, ValueError):
        return JsonResponse({'error': 'Invalid product or quantity.'}, status=400)
    if str(product_id) not in cart.cart or not 1 <= product_qty <= 99:
        return JsonResponse({'error': 'Invalid cart item or quantity.'}, status=400)
    cart.update(product=product_id, quantity=product_qty)
    return JsonResponse({'qty': len(cart)})
    
def cart_delete(request):
    if request.method != 'POST' or request.POST.get('action') != 'post':
        return JsonResponse({'error': 'Invalid request.'}, status=400)
    cart = Cart(request)
    try:
        product_id = int(request.POST.get('product_id', ''))
    except (TypeError, ValueError):
        return JsonResponse({'error': 'Invalid product.'}, status=400)
    cart.delete(product=product_id)
    return JsonResponse({'product': product_id, 'qty': len(cart)})
