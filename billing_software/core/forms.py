from django import forms
from .models import Customer, Room
from .models import Invoice, InvoiceItem, GuestMember
from django.forms import inlineformset_factory

class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['name', 'email', 'phone', 'address']

class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = ['room_number', 'room_type', 'price', 'availability', 'description']

class InvoiceForm(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = ['customer', 'invoice_number', 'room_no', 'total_members', 'check_in_time', 'check_out_time']

InvoiceItemFormSet = inlineformset_factory(
    Invoice, InvoiceItem,
    fields=('room', 'description', 'quantity', 'unit_price'),
    extra=1, can_delete=True
)

GuestMemberFormSet = inlineformset_factory(
    Invoice, 
    GuestMember,
    fk_name='invoice',
    fields=('full_name', 'address', 'aadhaar_no', 'contact_number', 'aadhaar_copy', 'signature_checkin', 'signature_checkout'),
    extra=1, can_delete=True
)