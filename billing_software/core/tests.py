from django.test import TestCase
from decimal import Decimal

from .models import Room, Customer, Invoice, InvoiceItem, GuestMember, ServiceToken


class RoomInvoiceTests(TestCase):
    def setUp(self):
        self.room = Room.objects.create(
            room_number='101', room_type='single', price=Decimal('1000.00'), availability=True
        )
        self.customer = Customer.objects.create(name='Test Cust', email='test@example.com')

    def test_invoice_item_defaults_price_from_room(self):
        invoice = Invoice.objects.create(customer=self.customer, invoice_number='INVTEST1', room_no=self.room.room_number, total_amount=0)
        item = InvoiceItem(invoice=invoice, room=self.room, quantity=2, unit_price=Decimal('0.00'))
        item.save()
        self.assertEqual(item.unit_price, self.room.price)
        self.assertEqual(item.total, self.room.price * item.quantity)

    def test_guest_member_count_updates(self):
        invoice = Invoice.objects.create(customer=self.customer, invoice_number='INVTEST2', room_no=self.room.room_number)
        GuestMember.objects.create(invoice=invoice, full_name='A')
        GuestMember.objects.create(invoice=invoice, full_name='B')
        invoice.total_members = invoice.members.count()
        invoice.save()
        self.assertEqual(invoice.total_members, 2)
    def test_service_token_qr_renders(self):
        """Service token detail should render a QR img that points to a QR provider with encoded data."""
        invoice = Invoice.objects.create(customer=self.customer, invoice_number='INVQR1', room_no=self.room.room_number)
        token = ServiceToken.objects.create(invoice=invoice, room_no=invoice.room_no)
        # create a staff user and login so we can view the token detail page (staff-only)
        from django.contrib.auth import get_user_model
        User = get_user_model()
        staff = User.objects.create_user('staffuser', 'staff@example.com', 'password')
        staff.is_staff = True
        staff.save()
        self.client.force_login(staff)

        url = f"/service/token/{token.token}/"
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        content = resp.content.decode()
        # ensure an img tag with the qrserver provider exists
        self.assertIn('api.qrserver.com', content)
        # ensure the token UUID appears in the rendered token URL
        self.assertIn(str(token.token), content)

    def test_guest_order_qr_renders(self):
        """A staff user should be able to view a QR page for the public guest-order URL."""
        from django.contrib.auth import get_user_model
        User = get_user_model()
        staff = User.objects.create_user('staffuser2', 'staff2@example.com', 'password')
        staff.is_staff = True
        staff.save()
        self.client.force_login(staff)

        url = '/guest/order/qr/'
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        content = resp.content.decode()
        self.assertIn('api.qrserver.com', content)
        self.assertIn('/guest/order/', content)

    def test_service_request_thanks_hides_admin_nav(self):
        """After a guest submits a service request and lands on the thanks page, admin links should be hidden."""
        # create a service request (no staff login)
        sr = ServiceToken  # keep linter quiet
        from .models import ServiceRequest
        s = ServiceRequest.objects.create(room_no='999', description='Test')
        url = f"/service/thanks/{s.id}/"
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        content = resp.content.decode()
        # Admin nav items should not be present
        self.assertNotIn('Invoices', content)
        self.assertNotIn('Customers', content)
        self.assertNotIn('Rooms', content)
        # Menu link should preserve guest mode
        self.assertIn('/food/menu/?guest=1', content)
    def test_invoice_add_without_members_succeeds(self):
        """Posting an invoice with items but without guest member management keys should still succeed."""
        url = '/invoices/add/'
        data = {
            'customer': str(self.customer.id),
            'room_no': self.room.room_number,
            'total_members': '1',
            # items formset management
            'items-TOTAL_FORMS': '1',
            'items-INITIAL_FORMS': '0',
            'items-MIN_NUM_FORMS': '0',
            'items-MAX_NUM_FORMS': '1000',
            # one item
            'items-0-description': 'Test charge',
            'items-0-quantity': '1',
            'items-0-unit_price': '500.00',
        }
        resp = self.client.post(url, data)
        # should redirect on success
        self.assertEqual(resp.status_code, 302)
        inv = Invoice.objects.order_by('-id').first()
        self.assertIsNotNone(inv)
        self.assertEqual(inv.total_amount, Decimal('500.00'))

