from django.db import models
from django.conf import settings
from django.contrib.auth.models import User
from django.db.models.signals import post_save #will automatically allows use another profile
import uuid
# Create your models here.
class Product(models.Model):
    name= models.CharField(max_length=100)
    price=models.DecimalField(default=0, decimal_places=2 , max_digits=6)
    description=models.CharField(max_length=250, default='', blank=True , null=True) # if we don't need to type a description, we dont have to. 
    image=models.ImageField(upload_to='uploads/product/')
    #add sale stuff
    is_sale = models.BooleanField(default=False) #not on sale
    sale_price = models.DecimalField(default=0, decimal_places=2 , max_digits=6)
    video = models.FileField(upload_to='uploads/videos/', blank=True, null=True)
    def __str__(self):
        return self.name


#create customer profile


class Profile(models.Model):
    user=models.OneToOneField(User, on_delete=models.CASCADE)
    date_modified = models.DateTimeField(User, auto_now=True) # not needed just for handy purpose
    phone = models.CharField(max_length=20, blank=True)
    address1 = models.CharField(max_length=200, blank=True)
    address2 = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=200, blank=True)
    state = models.CharField(max_length=200, blank=True)
    zipcode = models.CharField(max_length=200, blank=True)
    country = models.CharField(max_length=200, blank=True)
    def __str__(self):
        return self.user.username


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PROCESSING = 'processing', 'Processing'
        SHIPPED = 'shipped', 'Shipped'
        DELIVERED = 'delivered', 'Delivered'
        CANCELLED = 'cancelled', 'Cancelled'

    order_number = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='orders')
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address1 = models.CharField(max_length=200)
    address2 = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100, blank=True)
    zipcode = models.CharField(max_length=20)
    country = models.CharField(max_length=100)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-created_at',)

    def __str__(self):
        return f'Order {self.order_number}'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('Product', on_delete=models.SET_NULL, null=True, blank=True, related_name='order_items')
    product_name = models.CharField(max_length=100)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField()

    @property
    def line_total(self):
        return self.unit_price * self.quantity

    def __str__(self):
        return f'{self.quantity} × {self.product_name}'

# create a user profile by default when user signs up


def create_profile(sender, instance, created, **kwargs): # will automatically create instance
    if created:
        user_profile = Profile(user=instance)
        user_profile.save()


#automate the profile thing
post_save.connect(create_profile, sender=User)
