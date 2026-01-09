from django.db import models
from django.utils import timezone


class Customer(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name


class Room(models.Model):
    ROOM_TYPES = [
        ('single', 'Single'),
        ('double', 'Double'),
        ('family', 'Family'),
        ('deluxe', 'Deluxe'),
    ]
    room_number = models.CharField(max_length=50, unique=True)
    room_type = models.CharField(max_length=20, choices=ROOM_TYPES, default='single')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    availability = models.BooleanField(default=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Room {self.room_number} ({self.get_room_type_display()})"


class Invoice(models.Model):
    """Invoice for a room booking / billing."""
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    invoice_number = models.CharField(max_length=20, unique=True)
    date = models.DateTimeField(default=timezone.now)
    due_date = models.DateTimeField(blank=True, null=True)
    room_no = models.CharField(max_length=20, blank=True, null=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total_members = models.PositiveIntegerField(default=1)
    check_in_time = models.DateTimeField(blank=True, null=True)
    check_out_time = models.DateTimeField(blank=True, null=True)
    paid = models.BooleanField(default=False)

    def __str__(self):
        return f"Invoice #{self.invoice_number} - Room {self.room_no or 'N/A'}"


class GuestMember(models.Model):
    """Represents a member staying under an invoice (guest)."""
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='members')
    full_name = models.CharField(max_length=200)
    address = models.TextField(blank=True, null=True)
    aadhaar_no = models.CharField(max_length=20, blank=True, null=True)
    contact_number = models.CharField(max_length=20, blank=True, null=True)
    aadhaar_copy = models.FileField(upload_to='aadhaar_copies/', blank=True, null=True)
    signature_checkin = models.ImageField(upload_to='signatures/checkin/', blank=True, null=True)
    signature_checkout = models.ImageField(upload_to='signatures/checkout/', blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.full_name} ({self.invoice.invoice_number})"


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='items')
    room = models.ForeignKey('Room', on_delete=models.SET_NULL, null=True, blank=True)
    description = models.TextField(blank=True, null=True)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)

    def save(self, *args, **kwargs):
        # default unit_price from room if provided
        if self.room and (not self.unit_price or self.unit_price == 0):
            self.unit_price = self.room.price
        self.total = self.quantity * self.unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        name = self.room.room_number if self.room else (self.description[:30] or 'Item')
        return f"{name} x {self.quantity}"


class Payment(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(default=timezone.now)
    payment_method = models.CharField(max_length=50, choices=[
        ('cash', 'Cash'),
        ('card', 'Card'),
        ('upi', 'UPI'),
        ('bank', 'Bank Transfer')
    ])
    transaction_id = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"Payment for Invoice #{self.invoice.invoice_number}"


# --------------------
# Food ordering models
# --------------------
class FoodItem(models.Model):
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    available = models.BooleanField(default=True)
    # Optional image for display on the public menu
    image = models.ImageField(upload_to='food_images/', blank=True, null=True)

    def __str__(self):
        return f"{self.name} - ₹{self.price}"


class FoodOrder(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('preparing', 'Preparing'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='food_orders')
    guest = models.ForeignKey(GuestMember, on_delete=models.SET_NULL, null=True, blank=True, related_name='food_orders')
    ordered_at = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    note = models.TextField(blank=True, null=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    def __str__(self):
        return f"Order #{self.id} for {self.invoice.invoice_number} ({self.get_status_display()})"

    def recalc_total(self):
        total = sum(item.total for item in self.items.all())
        self.total_amount = total
        self.save()


class FoodOrderItem(models.Model):
    order = models.ForeignKey(FoodOrder, on_delete=models.CASCADE, related_name='items')
    food = models.ForeignKey(FoodItem, on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)

    def save(self, *args, **kwargs):
        if self.food and (not self.unit_price or self.unit_price == 0):
            self.unit_price = self.food.price
        self.total = self.quantity * self.unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.food.name if self.food else 'Item'} x {self.quantity}"


# --------------------
# Service requests & QR tokens
# --------------------
import uuid
from django.contrib.auth import get_user_model

class ServiceRequest(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    invoice = models.ForeignKey(Invoice, on_delete=models.SET_NULL, null=True, blank=True, related_name='service_requests')
    room_no = models.CharField(max_length=20, blank=True, null=True)
    guest_name = models.CharField(max_length=200, blank=True, null=True)
    guest_contact = models.CharField(max_length=50, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    assigned_to = models.ForeignKey(get_user_model(), on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_service_requests')
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"ServiceRequest #{self.id} - {self.get_status_display()} ({self.room_no or 'N/A'})"


class ServiceToken(models.Model):
    """A short-lived or long-lived token that maps to a room or invoice and can be shared as a QR code."""
    token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    invoice = models.ForeignKey(Invoice, on_delete=models.SET_NULL, null=True, blank=True, related_name='service_tokens')
    room_no = models.CharField(max_length=20, blank=True, null=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField(blank=True, null=True)

    def is_valid(self):
        if not self.active:
            return False
        if self.expires_at and timezone.now() > self.expires_at:
            return False
        return True

    def __str__(self):
        return str(self.token)


class Notification(models.Model):
    """Simple notification for staff when guests create service requests."""
    service_request = models.ForeignKey(ServiceRequest, on_delete=models.SET_NULL, null=True, blank=True, related_name='notifications')
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification #{self.id} - {'read' if self.is_read else 'unread'}"

