from django.contrib import admin

# Register your models here.
from .models import Product, Profile, Order, OrderItem
from django.contrib.auth.models import User

admin.site.register(Product)
admin.site.register(Profile)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ('product_name', 'unit_price', 'quantity')
    readonly_fields = ('product_name', 'unit_price', 'quantity')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'user', 'status', 'total', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('=order_number', 'user__username', 'email', 'full_name')
    readonly_fields = ('order_number', 'user', 'total', 'created_at')
    inlines = (OrderItemInline,)

# mix profile info and user info


class ProfileInline(admin.StackedInline): #has to be listed in inline
    model = Profile


class UserAdmin(admin.ModelAdmin):
    model = User
    fields = ['username', 'first_name', 'last_name', 'email']
    inlines = [ProfileInline]

# unregister the old way
admin.site.unregister(User)


# re-register the new way
admin.site.register(User, UserAdmin)
