from django.test import TestCase
from .models import Customer, Room, Invoice, FoodItem, FoodOrder, FoodOrderItem
from django.urls import reverse

class FoodOrderingTests(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(name='Test Cust', email='t@test.com')
        self.invoice = Invoice.objects.create(customer=self.customer, invoice_number='INV-00001', total_amount=0.00)
        self.food1 = FoodItem.objects.create(name='Burger', price=100.00)
        self.food2 = FoodItem.objects.create(name='Pizza', price=200.00)

    def test_place_food_order_creates_invoice_items(self):
        # create order with items
        order = FoodOrder.objects.create(invoice=self.invoice)
        item1 = FoodOrderItem.objects.create(order=order, food=self.food1, quantity=2, unit_price=self.food1.price)
        item2 = FoodOrderItem.objects.create(order=order, food=self.food2, quantity=1, unit_price=self.food2.price)
        order.recalc_total()
        # add to invoice as view would do
        for it in order.items.all():
            self.invoice.items.create(description=it.food.name, quantity=it.quantity, unit_price=it.unit_price, total=it.total)
        self.invoice.total_amount = sum(i.total for i in self.invoice.items.all())
        self.invoice.save()
        self.assertEqual(self.invoice.items.count(), 2)
        self.assertEqual(float(self.invoice.total_amount), float(2*100 + 1*200))

    def test_food_order_view(self):
        url = reverse('food_order_add', args=[self.invoice.id])
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
