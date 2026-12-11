from django.shortcuts import render
from django.http import HttpResponse, Http404
from django.views.generic.edit import CreateView
from django.shortcuts import redirect

from .models import Product, Purchase, PromoCode

# Create your views here.
def get_available_products(request):
    """
    Возвращает обычные товары и товары,
    доступные по введенному промокоду.
    """
    products = Product.objects.filter(promo_codes__isnull=True)

    promo_code = request.session.get('promo_code')

    if promo_code:
        try:
            promo = PromoCode.objects.get(
                code=promo_code,
                active=True
            )
            products = products | Product.objects.filter(
                promo_codes=promo
            )
        except PromoCode.DoesNotExist:
            pass

    return products.distinct()


def index(request):
    error = None

    if request.method == 'POST':
        code = request.POST.get('promo_code', '').strip().upper()

        if code:
            if PromoCode.objects.filter(
                code=code,
                active=True
            ).exists():
                request.session['promo_code'] = code
            else:
                request.session.pop('promo_code', None)
                error = 'Промокод не найден или неактивен.'
        else:
            request.session.pop('promo_code', None)

        if error is None:
            return redirect('index')

    products = get_available_products(request)

    context = {
        'products': products,
        'promo_code': request.session.get('promo_code', ''),
        'error': error,
    }

    return render(request, 'shop/index.html', context)


class PurchaseCreate(CreateView):
    model = Purchase
    fields = ['product', 'person', 'address']

    def dispatch(self, request, *args, **kwargs):
        available_products = get_available_products(request)

        if not available_products.filter(
            pk=kwargs['product_id']
        ).exists():
            raise Http404('Товар недоступен.')

        return super().dispatch(request, *args, **kwargs)

    def get_form(self, form_class=None):
        form = super().get_form(form_class)

        # Нельзя подменить ID товара при отправке формы.
        form.fields['product'].queryset = (
            get_available_products(self.request).filter(
                pk=self.kwargs['product_id']
            )
        )

        form.initial['product'] = self.kwargs['product_id']

        return form

    def form_valid(self, form):
        self.object = form.save()
        return HttpResponse(
            f'Спасибо за покупку, {self.object.person}!'
        )
