from django.test import TestCase
from decimal import Decimal

from .models import Room, Customer, Invoice, InvoiceItem, GuestMember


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

