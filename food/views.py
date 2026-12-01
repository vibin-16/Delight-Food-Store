from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponseNotAllowed, JsonResponse

from delight import settings 
from .forms import SignUpForm , UpdateUserForm , ChangePasswordForm, UserInfoForm, CheckoutForm, ContactForm
from django.contrib import messages
from .models import Product , Profile, Order, OrderItem
from django.contrib.auth.models import User
from cart.cart import Cart


import secrets
import time
from django.core.mail import send_mail, EmailMessage

# Create your views here.
def delight(request):
    products = Product.objects.all()
    return render(request, 'Delighfood.html', {
        'products': products,
        'sale_products': products.filter(is_sale=True),
    })


def _product_api_data(request, product):
    return {
        'id': product.pk,
        'name': product.name,
        'description': product.description or '',
        'price': str(product.price),
        'is_sale': product.is_sale,
        'sale_price': str(product.sale_price) if product.is_sale else None,
        'image_url': request.build_absolute_uri(product.image.url) if product.image else None,
    }


def api_product_list(request):
    if request.method != 'GET':
        response = JsonResponse({'error': 'Only GET requests are supported.'}, status=405)
        response['Allow'] = 'GET'
        return response

    products = Product.objects.all().order_by('id')
    search = request.GET.get('q', '').strip()
    if search:
        products = products.filter(Q(name__icontains=search) | Q(description__icontains=search))

    return JsonResponse({
        'count': products.count(),
        'results': [_product_api_data(request, product) for product in products],
    })


def api_product_detail(request, pk):
    if request.method != 'GET':
        response = JsonResponse({'error': 'Only GET requests are supported.'}, status=405)
        response['Allow'] = 'GET'
        return response

    product = Product.objects.filter(pk=pk).first()
    if product is None:
        return JsonResponse({'error': 'Product not found.'}, status=404)
    return JsonResponse(_product_api_data(request, product))


def about(request):
    return render(request, 'about.html')


def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        email = EmailMessage(
            subject=f"Delight website: {data['subject']}",
            body=f"From: {data['name']}\nEmail: {data['email']}\n\n{data['message']}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[settings.CONTACT_EMAIL],
            reply_to=[data['email']],
        )
        email.send(fail_silently=False)
        messages.success(request, 'Thanks for reaching out. Your message has been sent.')
        return redirect('contact')
    return render(request, 'contact.html', {'form': form})


# def login_user(request):
#     if request.method == "POST": 
#         username = request.POST['username'] #username - login page name in the form.
#         password = request.POST['password']
#         user = authenticate(request, username=username, password=password)
#         if user is not None:
#             login(request, user)
#             messages.success(request, ("You Have Been Logged In!"))
#             return redirect('delight')
#         else:
#             messages.success(request, ("There was an error, please try again..."))
#             return redirect('login')
#     else:
#         return render(request, 'login.html', {})


def login_user(request):
    if request.method == "POST":
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # Generate OTP
            otp = f"{secrets.randbelow(1_000_000):06d}"
            request.session['otp'] = str(otp)
            request.session['otp_username'] = user.username
            request.session['otp_created_at'] = time.time()
            request.session['otp_attempts'] = 0

            if not user.email:
                messages.error(request, "This account has no email address. Contact the site administrator.")
                for key in ('otp', 'otp_username', 'otp_created_at', 'otp_attempts'):
                    request.session.pop(key, None)
                return redirect('login')

            # Send OTP to user's email
            send_mail(
                subject='Your OTP Code',
                message=f'Your OTP is: {otp}',
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[user.email],
                fail_silently=False,
            )

            return render(request, 'otp_verify.html', {'username': username})
        else:
            messages.error(request, "Invalid credentials. Try again.")
            return redirect('login')
    return render(request, 'login.html')

def verify_otp(request):
    if request.method == "POST":
        entered_otp = request.POST.get('otp', '').strip()
        username = request.session.get('otp_username')
        issued_at = request.session.get('otp_created_at')

        if not username or not issued_at or time.time() - issued_at > 300:
            for key in ('otp', 'otp_username', 'otp_created_at', 'otp_attempts'):
                request.session.pop(key, None)
            messages.error(request, "Your verification code expired. Please log in again.")
            return redirect('login')

        if request.session.get('otp_attempts', 0) >= 5:
            for key in ('otp', 'otp_username', 'otp_created_at', 'otp_attempts'):
                request.session.pop(key, None)
            messages.error(request, "Too many incorrect codes. Please log in again.")
            return redirect('login')

        if secrets.compare_digest(entered_otp, request.session.get('otp', '')):
            user = User.objects.filter(username=username).first()
            if user is None:
                return redirect('login')
            login(request, user)
            for key in ('otp', 'otp_username', 'otp_created_at', 'otp_attempts'):
                request.session.pop(key, None)
            messages.success(request, "OTP verified. You are now logged in.")
            return redirect('delight')
        else:
            request.session['otp_attempts'] = request.session.get('otp_attempts', 0) + 1
            messages.error(request, "Invalid OTP.")
            return render(request, 'otp_verify.html')
    return redirect('login')


def logout_user(request):
    logout(request)
    messages.success(request, ("You have been logged out...Thanks for stopping by..."))
    return redirect('delight')

def register_user(request):
    form  = SignUpForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request,'Registeration successfull...')
        return redirect('login')
    return render(request,'register.html',{'form':form})

def product(request,pk):
    product = get_object_or_404(Product, id=pk)
    return render(request,'product.html',{'product':product})

def update_user(request):
    if request.user.is_authenticated:
        # Get the full User object of the person who is logged in, from the database.
        current_user = User.objects.get(id=request.user.id) # Used to update only that user's information.
        # request.POST or None- Passes form data if it’s a POST request; else, passes None
        #  instance=current_user - Binds the form to the current_user object so it updates existing data instead of creating a new user
        user_form = UpdateUserForm(request.POST or None, instance=current_user) 
        if user_form.is_valid():
            user_form.save()
            login(request, current_user)
            messages.success(request, "User Has Been Updated!!")
            return redirect('delight')
        return render(request, "update_user.html", {'user_form':user_form})
    else:
        messages.success(request, "You Must Be Logged In To Access That Page!!")
        return redirect('delight')

def update_password(request):
    if request.user.is_authenticated:
        current_user = request.user
        # Did they fill out the form
        if request.method  == 'POST':
            #dfg
            form = ChangePasswordForm(current_user, request.POST)
            # if the form is valid
            if form.is_valid():
                form.save()
                messages.success(request, "Your Password Has Been Updated...")
                login(request, current_user)
                return redirect('update_user')
            else:
                for error in list(form.errors.values()):
                    messages.error(request, error)
                    return redirect('update_password')
        else:
            form = ChangePasswordForm(current_user)
            return render(request, "update_password.html", {'form':form})
    else: 
        messages.success(request, "You Must Be Logged In To View That Page...")
        return redirect('delight')


def update_info(request):
    if request.user.is_authenticated:
        # Get Current User
        # current_user = Profile.objects.get(user__id=request.user.id)
        current_user, created = Profile.objects.get_or_create(user=request.user)

        # Get Current User's Shipping Info
#       shipping_user = ShippingAddress.objects.get(user__id=request.user.id)
       
        # Get original User Form
        form = UserInfoForm(request.POST or None, instance=current_user)
#       # Get User's Shipping Form
#       shipping_form = ShippingForm(request.POST or None, instance=shipping_user)      
        if form.is_valid():
            # Save original form
            form.save()
#           # Save shipping form
#           shipping_form.save()
            messages.success(request, "Your Info Has Been Updated!!")
            return redirect('delight')
        return render(request, "update_info.html", {'form':form})
    else:
        messages.success(request, "You Must Be Logged In To Access That Page!!")
        return redirect('delight')


@login_required
def checkout(request):
    cart = Cart(request)
    if not cart.cart:
        messages.info(request, 'Your cart is empty.')
        return redirect('cart_summary')

    profile = Profile.objects.filter(user=request.user).first()
    initial = {
        'full_name': request.user.get_full_name(),
        'email': request.user.email,
    }
    if profile:
        initial.update({
            'phone': profile.phone,
            'address1': profile.address1,
            'address2': profile.address2,
            'city': profile.city,
            'state': profile.state,
            'zipcode': profile.zipcode,
            'country': profile.country,
        })

    form = CheckoutForm(request.POST or None, initial=initial)
    products = list(cart.get_prods())
    cart_items = []
    total = 0
    for product in products:
        try:
            quantity = int(cart.cart.get(str(product.pk), 0))
        except (TypeError, ValueError):
            continue
        if not 1 <= quantity <= 99:
            continue
        unit_price = product.sale_price if product.is_sale else product.price
        cart_items.append({'product': product, 'quantity': quantity, 'unit_price': unit_price})
        total += unit_price * quantity

    if not cart_items:
        messages.error(request, 'Your cart no longer contains valid products. Please add them again.')
        cart.cart.clear()
        request.session.modified = True
        return redirect('cart_summary')

    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        with transaction.atomic():
            order = Order.objects.create(
                user=request.user,
                full_name=data['full_name'],
                email=data['email'],
                phone=data['phone'],
                address1=data['address1'],
                address2=data['address2'],
                city=data['city'],
                state=data['state'],
                zipcode=data['zipcode'],
                country=data['country'],
                total=total,
            )
            OrderItem.objects.bulk_create([
                OrderItem(
                    order=order,
                    product=item['product'],
                    product_name=item['product'].name,
                    unit_price=item['unit_price'],
                    quantity=item['quantity'],
                )
                for item in cart_items
            ])
        cart.cart.clear()
        request.session.modified = True
        messages.success(request, 'Your order has been placed.')
        return redirect('order_detail', order_number=order.order_number)

    return render(request, 'checkout.html', {
        'form': form,
        'cart_items': cart_items,
        'total': total,
    })


@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'order_list.html', {'orders': orders})


@login_required
def order_detail(request, order_number):
    order = get_object_or_404(Order, user=request.user, order_number=order_number)
    return render(request, 'order_detail.html', {'order': order})
