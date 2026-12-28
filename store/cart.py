from decimal import Decimal
from .models import Product

CART_SESSION_ID = 'cart'

class Cart:
    def __init__(self, request):
        self.session = request.session
        self.cart = self.session.get(CART_SESSION_ID, {})

    def add(self, product, quantity=1, override=False):
        key = str(product.id)
        if key not in self.cart:
            self.cart[key] = {'quantity': 0, 'price': str(product.price)}
        self.cart[key]['quantity'] = quantity if override else self.cart[key]['quantity'] + quantity
        self.cart[key]['quantity'] = max(1, min(self.cart[key]['quantity'], product.stock or 1))
        self.save()

    def remove(self, product):
        self.cart.pop(str(product.id), None)
        self.save()

    def save(self):
        self.session[CART_SESSION_ID] = self.cart
        self.session.modified = True

    def clear(self):
        self.session.pop(CART_SESSION_ID, None)
        self.session.modified = True

    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())

    def __iter__(self):
        products = Product.objects.filter(id__in=self.cart.keys(), is_active=True)
        cart_copy = self.cart.copy()
        for product in products:
            item = cart_copy[str(product.id)]
            item['product'] = product
            item['price'] = Decimal(item['price'])
            item['total_price'] = item['price'] * item['quantity']
            yield item

    def subtotal(self):
        return sum((item['total_price'] for item in self), Decimal('0'))

    def shipping(self):
        subtotal = self.subtotal()
        return Decimal('0') if subtotal >= 1500 or subtotal == 0 else Decimal('49')

    def total(self):
        return self.subtotal() + self.shipping()
