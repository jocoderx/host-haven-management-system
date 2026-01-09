from django.test import TestCase
from django.urls import reverse
from .models import FoodItem, FoodOrder, Invoice, Customer, ServiceRequest

class PublicOrderTests(TestCase):
    def setUp(self):
        # keep food items for other tests, but public guest request doesn't need them
        self.food1 = FoodItem.objects.create(name='Fish Curry', price=120.00)
        self.food2 = FoodItem.objects.create(name='Bebinca', price=100.00)

    def test_public_service_request_creates_request_and_invoice(self):
        url = reverse('public_food_order')
        data = {
            'room_no': '101',
            'guest_name': 'John Doe',
            'description': 'Please send extra towels.'
        }
        resp = self.client.post(url, data)
        # should redirect to thanks
        self.assertEqual(resp.status_code, 302)
        srs = ServiceRequest.objects.all()
        self.assertEqual(srs.count(), 1)
        sr = srs.first()
        self.assertEqual(sr.room_no, '101')
        self.assertEqual(sr.description, 'Please send extra towels.')
        # invoice should be created and linked
        self.assertIsNotNone(sr.invoice)
        self.assertEqual(sr.invoice.room_no, '101')
        # notification should be created
        from .models import Notification
        self.assertEqual(Notification.objects.count(), 1)

    def test_pending_service_request_count(self):
        # create a public service request
        self.client.post(reverse('public_food_order'), {
            'room_no': '102',
            'guest_name': 'Jane',
            'description': 'AC not working.'
        })
        # open service requests should be present
        resp_count = ServiceRequest.objects.filter(status='open').count()
        self.assertEqual(resp_count, 1)
        # notification should be present and unread
        from .models import Notification
        self.assertEqual(Notification.objects.filter(is_read=False).count(), 1)

    def test_food_menu_shows_images(self):
        # Ensure default image is shown when food item has no image
        resp = self.client.get(reverse('food_menu'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'images/food/food_default.svg')

    def test_food_menu_renders_with_or_without_notification_service_request(self):
        # Create notification without a service_request (should not crash template)
        from .models import Notification
        Notification.objects.create(service_request=None, message='No SR attached')
        # create a staff user so the notifications dropdown appears
        from django.contrib.auth import get_user_model
        User = get_user_model()
        u = User.objects.create_user('admin', 'admin@example.com', 'pass')
        u.is_staff = True
        u.save()
        self.client.login(username='admin', password='pass')
        resp = self.client.get(reverse('food_menu'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'No SR attached')

    def test_public_menu_order_creates_order(self):
        # public ordering of a food item via menu should create FoodOrder and item and redirect to thanks
        food = FoodItem.objects.create(name='Prawn Fry', price=150.00)
        resp = self.client.post(reverse('public_food_order_menu'), {'room_no': '201', 'food_id': food.id, 'quantity': '2'})
        # should redirect to thanks
        self.assertEqual(resp.status_code, 302)
        orders = FoodOrder.objects.all()
        self.assertEqual(orders.count(), 1)
        order = orders.first()
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(order.total_amount, food.price * 2)
        # notification created
        from .models import Notification
        self.assertTrue(Notification.objects.filter(message__icontains='Prawn Fry').exists())
