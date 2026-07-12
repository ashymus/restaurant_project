from decimal import Decimal
from .models import Product


class Cart:

    def __init__(self, request):
        self.session = request.session

        cart = self.session.get('cart')

        if not cart:
            cart = self.session['cart'] = {}

        self.cart = cart


    def add(self, food_id):

        food_id = str(food_id)

        if food_id not in self.cart:
            self.cart[food_id] = 1
        else:
            self.cart[food_id] += 1

        self.save()


    def remove(self, food_id):

        food_id = str(food_id)

        if food_id in self.cart:
            del self.cart[food_id]

        self.save()


    def decrease(self, food_id):

        food_id = str(food_id)

        if food_id in self.cart:
            self.cart[food_id] -= 1

            if self.cart[food_id] <= 0:
                del self.cart[food_id]

        self.save()


    def save(self):
        self.session.modified = True


    def get_items(self):
        ids = list(self.cart.keys())
        foods = Product.objects.filter(id__in=ids)

        valid_ids = {str(food.id) for food in foods}
        for food_id in ids:
            if food_id not in valid_ids:
                del self.cart[food_id]
        self.save()

        items = []
        total = Decimal('0.00')

        for food in foods:
            if not food.pk:
                continue
            qty = self.cart[str(food.id)]
            subtotal = food.price * qty
            total += subtotal
            items.append({
                "food": food,
                "qty": qty,
                "subtotal": subtotal,
            })

        return items, total

    def count(self):
        return sum(self.cart.values())