
from django.urls import path
from . import views

urlpatterns = [
   
    path('', views.delight, name='delight'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('api/products/', views.api_product_list, name='api_product_list'),
    path('api/products/<int:pk>/', views.api_product_detail, name='api_product_detail'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('register/', views.register_user, name='register'),
    path('product/<int:pk>', views.product, name='product'),
    path('update_user/', views.update_user, name='update_user'),
    path('update_password/', views.update_password, name='update_password'),
    path('update_info/', views.update_info, name='update_info'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('checkout/', views.checkout, name='checkout'),
    path('orders/', views.order_list, name='order_list'),
    path('orders/<uuid:order_number>/', views.order_detail, name='order_detail'),
]
