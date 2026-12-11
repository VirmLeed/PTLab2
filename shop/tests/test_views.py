from django.test import TestCase, Client
from django.urls import reverse

from shop.models import Product, Purchase, PromoCode


class ShopViewsTestCase(TestCase):

    def setUp(self):
        self.client = Client()

        self.gamer_promo = PromoCode.objects.create(
            code='GAYMER'
        )

        self.office_promo = PromoCode.objects.create(
            code='OFFICE'
        )

        self.public_product = Product.objects.create(
            name='Обычный компьютер',
            price=45000
        )

        self.gamer_product = Product.objects.create(
            name='Игровой компьютер',
            price=120000
        )

        self.office_product = Product.objects.create(
            name='Офисный компьютер',
            price=65000
        )

        self.gamer_product.promo_codes.add(
            self.gamer_promo
        )

        self.office_product.promo_codes.add(
            self.office_promo
        )

    def test_webpage_accessibility(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)

    def test_public_products_display(self):
        response = self.client.get('/')

        self.assertContains(response, 'Обычный компьютер')
        self.assertNotContains(response, 'Игровой компьютер')
        self.assertNotContains(response, 'Офисный компьютер')

    def test_valid_gamer_promocode(self):
        response = self.client.post(
            '/',
            {'promo_code': 'GAYMER'}
        )

        self.assertRedirects(response, reverse('index'))

        response = self.client.get('/')

        self.assertContains(response, 'Обычный компьютер')
        self.assertContains(response, 'Игровой компьютер')
        self.assertNotContains(response, 'Офисный компьютер')

    def test_valid_office_promocode(self):
        self.client.post(
            '/',
            {'promo_code': 'OFFICE'}
        )

        response = self.client.get('/')

        self.assertContains(response, 'Офисный компьютер')
        self.assertNotContains(response, 'Игровой компьютер')

    def test_invalid_promocode(self):
        response = self.client.post(
            '/',
            {'promo_code': 'random'}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Промокод не найден')

        response = self.client.get('/')

        self.assertNotContains(response, 'Игровой компьютер')

    def test_promocode_case_insensitive(self):
        response = self.client.post(
            '/',
            {'promo_code': 'gaymer'}
        )

        self.assertRedirects(response, reverse('index'))

        response = self.client.get('/')

        self.assertContains(response, 'Игровой компьютер')

    def test_empty_promocode_clears_session(self):
        self.client.post(
            '/',
            {'promo_code': 'GAYMER'}
        )

        self.client.post(
            '/',
            {'promo_code': ''}
        )

        response = self.client.get('/')

        self.assertNotContains(response, 'Игровой компьютер')
        self.assertNotContains(response, 'GAYMER')

    def test_inactive_promocode(self):
        self.gamer_promo.active = False
        self.gamer_promo.save()

        response = self.client.post(
            '/',
            {'promo_code': 'GAYMER'}
        )

        self.assertContains(response, 'Промокод не найден')

    def test_buy_public_product(self):
        response = self.client.get(
            reverse(
                'buy',
                kwargs={'product_id': self.public_product.id}
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_buy_promotional_product_without_code(self):
        response = self.client.get(
            reverse(
                'buy',
                kwargs={'product_id': self.gamer_product.id}
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_buy_promotional_product_with_code(self):
        self.client.post(
            '/',
            {'promo_code': 'GAYMER'}
        )

        response = self.client.get(
            reverse(
                'buy',
                kwargs={'product_id': self.gamer_product.id}
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_successful_purchase(self):
        response = self.client.post(
            reverse(
                'buy',
                kwargs={'product_id': self.public_product.id}
            ),
            {
                'product': self.public_product.id,
                'person': 'Ivanov',
                'address': 'Moscow'
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Спасибо за покупку, Ivanov!')

        self.assertEqual(Purchase.objects.count(), 1)

    def test_purchase_with_invalid_product_id(self):
        response = self.client.get('/buy/99999/')

        self.assertEqual(response.status_code, 404)

    def test_cannot_change_product_during_purchase(self):
        response = self.client.post(
            reverse(
                'buy',
                kwargs={'product_id': self.public_product.id}
            ),
            {
                'product': self.gamer_product.id,
                'person': 'Ivanov',
                'address': 'Moscow'
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Purchase.objects.count(), 0)
