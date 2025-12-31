from django.contrib import admin
from .models import Customer, Room, Invoice, InvoiceItem, Payment, GuestMember


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'created_at')
    search_fields = ('name', 'email')


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('room_number', 'room_type', 'price', 'availability')
    search_fields = ('room_number',)

class InvoiceItemInline(admin.TabularInline):
    model = InvoiceItem
    extra = 1


class GuestMemberInline(admin.StackedInline):
    model = GuestMember
    extra = 1
    fields = ('full_name', 'aadhaar_no', 'contact_number', 'address', 'aadhaar_copy', 'signature_checkin', 'signature_checkout')


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('invoice_number', 'customer', 'date', 'room_no', 'total_members', 'total_amount', 'paid')
    inlines = [InvoiceItemInline, GuestMemberInline]


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('invoice', 'amount_paid', 'payment_date', 'payment_method')
