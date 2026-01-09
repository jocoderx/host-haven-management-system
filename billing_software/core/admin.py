from django.contrib import admin
from .models import Customer, Room, Invoice, InvoiceItem, Payment, GuestMember


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'created_at')
    search_fields = ('name', 'email')


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('room_number', 'room_type', 'price', 'availability_status')
    search_fields = ('room_number',)

    def availability_status(self, obj):
        """Return a boolean for availability, guarding against non-boolean values in DB."""
        # If stored value is None, leave as None so admin displays 'unknown'
        val = getattr(obj, 'availability', None)
        if val is None:
            return None
        # Coerce integers and other truthy/falsy values to bool
        try:
            return bool(val)
        except Exception:
            return None
    availability_status.boolean = True
    availability_status.admin_order_field = 'availability'
    availability_status.short_description = 'Availability'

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


# Food ordering admin
from .models import FoodItem, FoodOrder, FoodOrderItem, ServiceRequest, ServiceToken, Notification

@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'available', 'image_preview')
    search_fields = ('name',)
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.image:
            return f'<img src="{obj.image.url}" style="max-height:60px;" />'
        return ''
    image_preview.allow_tags = True
    image_preview.short_description = 'Image'

class FoodOrderItemInline(admin.TabularInline):
    model = FoodOrderItem
    extra = 0

@admin.register(FoodOrder)
class FoodOrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'invoice', 'guest', 'status', 'ordered_at', 'total_amount')
    inlines = [FoodOrderItemInline]
    list_filter = ('status',)
    search_fields = ('invoice__invoice_number',)


@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'invoice', 'room_no', 'guest_name', 'status', 'created_at', 'assigned_to')
    list_filter = ('status', 'created_at')
    search_fields = ('room_no', 'guest_name', 'description', 'invoice__invoice_number')


@admin.register(ServiceToken)
class ServiceTokenAdmin(admin.ModelAdmin):
    list_display = ('token', 'invoice', 'room_no', 'active', 'created_at', 'expires_at')
    list_filter = ('active',)
    readonly_fields = ('token', 'created_at')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'service_request', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    readonly_fields = ('created_at',)
