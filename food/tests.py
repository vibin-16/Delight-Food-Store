from decimal import Decimal
import time

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Order, OrderItem, Product


class CheckoutFlowTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='buyer',
            email='buyer@example.com',
            password='Strong-test-password-123',
            first_name='Test',
            last_name='Buyer',
        )
        self.product = Product.objects.create(
            name='Spiced rice',
            price=Decimal('12.50'),
            sale_price=Decimal('9.50'),
            is_sale=True,
            image='uploads/product/rice.webp',
        )
        self.client.force_login(self.user)

    def set_cart(self, contents):
        session = self.client.session
        session['session_key'] = contents
        session.save()

    def checkout_data(self):
        return {
            'full_name': 'Test Buyer',
            'email': 'buyer@example.com',
            'phone': '555-0100',
            'address1': '10 Market Street',
            'address2': '',
            'city': 'Example City',
            'state': 'CA',
            'zipcode': '12345',
            'country': 'USA',
        }

    def test_checkout_saves_order_items_and_clears_cart(self):
        self.set_cart({str(self.product.pk): 2})

        response = self.client.post(reverse('checkout'), self.checkout_data())

        self.assertEqual(response.status_code, 302)
        order = Order.objects.get(user=self.user)
        self.assertEqual(order.total, Decimal('19.00'))
        self.assertEqual(order.email, 'buyer@example.com')
        item = OrderItem.objects.get(order=order)
        self.assertEqual(item.product_name, 'Spiced rice')
        self.assertEqual(item.unit_price, Decimal('9.50'))
        self.assertEqual(item.quantity, 2)
        self.assertEqual(self.client.session.get('session_key'), {})
        self.assertEqual(response.url, reverse('order_detail', args=[order.order_number]))

    def test_invalid_checkout_does_not_create_an_order_or_clear_cart(self):
        self.set_cart({str(self.product.pk): 1})

        response = self.client.post(reverse('checkout'), {'full_name': ''})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(self.client.session['session_key'], {str(self.product.pk): 1})

    def test_order_detail_is_only_visible_to_its_owner(self):
        order = Order.objects.create(
            user=self.user,
            full_name='Test Buyer',
            email='buyer@example.com',
            phone='555-0100',
            address1='10 Market Street',
            city='Example City',
            zipcode='12345',
            country='USA',
            total=Decimal('0.00'),
        )
        other_user = get_user_model().objects.create_user(
            username='other', password='Another-test-password-123'
        )
        self.client.force_login(other_user)

        response = self.client.get(reverse('order_detail', args=[order.order_number]))

        self.assertEqual(response.status_code, 404)

    def test_checkout_requires_login(self):
        self.client.logout()

        response = self.client.get(reverse('checkout'))

        self.assertRedirects(response, f"{reverse('login')}?next={reverse('checkout')}")


class OtpVerificationTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(username='otp-owner', password='Strong-test-password-123')
        self.other_user = user_model.objects.create_user(username='other-account', password='Another-test-password-123')

    def set_otp(self, username, created_at=None):
        session = self.client.session
        session['otp'] = '123456'
        session['otp_username'] = username
        session['otp_created_at'] = created_at if created_at is not None else time.time()
        session['otp_attempts'] = 0
        session.save()

    def test_otp_identity_comes_from_session_not_posted_username(self):
        self.set_otp(self.user.username)

        response = self.client.post(reverse('verify_otp'), {
            'otp': '123456',
            'username': self.other_user.username,
        })

        self.assertRedirects(response, reverse('delight'))
        self.assertEqual(self.client.session['_auth_user_id'], str(self.user.pk))

    def test_expired_otp_cannot_log_in(self):
        self.set_otp(self.user.username, created_at=time.time() - 301)

        response = self.client.post(reverse('verify_otp'), {'otp': '123456'})

        self.assertRedirects(response, reverse('login'))
        self.assertNotIn('_auth_user_id', self.client.session)


class ProductApiTests(TestCase):
    def setUp(self):
        self.petha = Product.objects.create(
            name='Kesar Petha',
            description='A traditional Indian sweet.',
            price=Decimal('250.00'),
            sale_price=Decimal('200.00'),
            is_sale=True,
            image='uploads/product/petha.webp',
        )
        Product.objects.create(
            name='Mango Pickle',
            description='A tangy accompaniment for meals.',
            price=Decimal('180.00'),
            image='uploads/product/pickle.webp',
        )

    def test_list_api_returns_json_product_data(self):
        response = self.client.get(reverse('api_product_list'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/json')
        data = response.json()
        self.assertEqual(data['count'], 2)
        self.assertEqual(data['results'][0]['id'], self.petha.pk)
        self.assertEqual(data['results'][0]['price'], '250.00')
        self.assertEqual(data['results'][0]['sale_price'], '200.00')
        self.assertTrue(data['results'][0]['image_url'].endswith('/media/uploads/product/petha.webp'))

    def test_list_api_can_search_name_or_description(self):
        response = self.client.get(reverse('api_product_list'), {'q': 'tangy'})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['count'], 1)
        self.assertEqual(response.json()['results'][0]['name'], 'Mango Pickle')

    def test_detail_api_returns_product_and_unknown_id_is_json_404(self):
        response = self.client.get(reverse('api_product_detail', args=[self.petha.pk]))
        missing_response = self.client.get(reverse('api_product_detail', args=[99999]))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['name'], 'Kesar Petha')
        self.assertEqual(missing_response.status_code, 404)
        self.assertEqual(missing_response.json(), {'error': 'Product not found.'})

    def test_api_rejects_non_get_requests(self):
        response = self.client.post(reverse('api_product_list'))

        self.assertEqual(response.status_code, 405)
        self.assertEqual(response['Allow'], 'GET')
        self.assertEqual(response.json(), {'error': 'Only GET requests are supported.'})
