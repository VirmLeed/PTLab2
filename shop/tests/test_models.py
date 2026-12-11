from django.test import TestCase
from shop.models import Product, Purchase, PromoCode
from datetime import datetime


class PromoCodeTestCase(TestCase):

    def setUp(self):
        self.promo = PromoCode.objects.create(
            code='GAMER2026'
        )

    def test_promocode_creation(self):
        self.assertEqual(self.promo.code, 'GAMER2026')
        self.assertTrue(self.promo.active)

    def test_promocode_string(self):
        self.assertEqual(str(self.promo), 'GAMER2026')

    def test_promocode_unique(self):
        from django.db import IntegrityError, transaction

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                PromoCode.objects.create(code='GAMER2026')

    def test_promocode_deactivation(self):
        self.promo.active = False
        self.promo.save()

        self.assertFalse(
            PromoCode.objects.get(code='GAMER2026').active
        )


class ProductTestCase(TestCase):

    def setUp(self):
        self.promo = PromoCode.objects.create(
            code='GAMER2026'
        )

        self.product = Product.objects.create(
            name='Gaming PC',
            price=120000
        )

        self.public_product = Product.objects.create(
            name='Office PC',
            price=45000
        )

        self.product.promo_codes.add(self.promo)

    def test_correctness_types(self):
        self.assertIsInstance(self.product.name, str)
        self.assertIsInstance(self.product.price, int)

    def test_correctness_data(self):
        self.assertEqual(self.product.name, 'Gaming PC')
        self.assertEqual(self.product.price, 120000)

    def test_product_string(self):
        self.assertEqual(str(self.product), 'Gaming PC')

    def test_product_promocode(self):
        self.assertIn(
            self.promo,
            self.product.promo_codes.all()
        )

    def test_public_product_without_promocode(self):
        self.assertEqual(
            self.public_product.promo_codes.count(),
            0
        )

    def test_multiple_promocodes(self):
        second_promo = PromoCode.objects.create(
            code='PRO2026'
        )

        self.product.promo_codes.add(second_promo)

        self.assertEqual(
            self.product.promo_codes.count(),
            2
        )


class PurchaseTestCase(TestCase):

    def setUp(self):
        self.product = Product.objects.create(
            name='Computer',
            price=50000
        )

        self.purchase = Purchase.objects.create(
            product=self.product,
            person='Ivanov',
            address='Svetlaya St.'
        )

    def test_correctness_types(self):
        self.assertIsInstance(self.purchase.person, str)
        self.assertIsInstance(self.purchase.address, str)
        self.assertIsInstance(self.purchase.date, datetime)

    def test_correctness_data(self):
        self.assertEqual(self.purchase.person, 'Ivanov')
        self.assertEqual(
            self.purchase.address,
            'Svetlaya St.'
        )

    def test_purchase_product(self):
        self.assertEqual(
            self.purchase.product,
            self.product
        )

    def test_purchase_string(self):
        self.assertEqual(
            str(self.purchase),
            'Ivanov - Computer'
        )
