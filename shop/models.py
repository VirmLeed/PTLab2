from django.db import models

# Create your models here.
class PromoCode(models.Model):
    code = models.CharField(max_length=50, unique=True)
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.code


class Product(models.Model):
    name = models.CharField(max_length=200)
    price = models.PositiveIntegerField()

    # Если у товара нет промокодов, он доступен всем.
    # Иначе товар доступен только по привязанным промокодам.
    promo_codes = models.ManyToManyField(
        PromoCode,
        blank=True,
        related_name='products'
    )

    def __str__(self):
        return self.name


class Purchase(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    person = models.CharField(max_length=200)
    address = models.CharField(max_length=200)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.person} - {self.product.name}'
