from decimal import Decimal

from django.contrib.sessions.middleware import SessionMiddleware
from django.test import RequestFactory, TestCase

from food.models import Product

from .cart import Cart


class CartTests(TestCase):
    def setUp(self):
        self.regular_product = Product.objects.create(
            name='Regular item',
            price=Decimal('10.00'),
            image='uploads/product/regular.webp',
        )
        self.sale_product = Product.objects.create(
            name='Sale item',
            price=Decimal('8.00'),
            sale_price=Decimal('5.00'),
            is_sale=True,
            image='uploads/product/sale.webp',
        )
        request = RequestFactory().get('/')
        SessionMiddleware(lambda req: None).process_request(request)
        request.session.save()
        self.cart = Cart(request)

    def test_repeated_adds_increment_the_cart_quantity(self):
        self.cart.add(self.regular_product, 2)
        self.cart.add(self.regular_product, 3)

        self.assertEqual(self.cart.get_quants()[str(self.regular_product.pk)], 5)
        self.assertEqual(len(self.cart), 5)

    def test_cart_rejects_quantities_over_the_limit(self):
        with self.assertRaises(ValueError):
            self.cart.add(self.regular_product, 100)

    def test_total_uses_sale_price_when_product_is_on_sale(self):
        self.cart.add(self.regular_product, 2)
        self.cart.add(self.sale_product, 1)

        self.assertEqual(self.cart.cart_total(), Decimal('25.00'))

    def test_update_and_delete_change_the_session_cart(self):
        self.cart.add(self.regular_product, 1)
        self.cart.update(self.regular_product.pk, 4)
        self.assertEqual(len(self.cart), 4)

        self.cart.delete(self.regular_product.pk)

        self.assertEqual(len(self.cart), 0)
