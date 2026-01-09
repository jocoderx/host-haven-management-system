from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.db import transaction
from django.utils import timezone
from django.contrib import messages
from django.conf import settings
from .models import Customer, Room, Invoice, InvoiceItem, Payment, FoodItem, FoodOrder, FoodOrderItem, GuestMember, ServiceRequest, ServiceToken, Notification
from django.forms import modelform_factory, inlineformset_factory
from .utils import render_to_pdf
from urllib.parse import quote_plus
from .forms import InvoiceForm, InvoiceItemFormSet, GuestMemberFormSet


# -----------------------------------
# HOME VIEW
# -----------------------------------
def home(request):
    # Dashboard view for authenticated staff/owners
    total_customers = Customer.objects.count()
    total_rooms = Room.objects.count()
    total_invoices = Invoice.objects.count()
    total_revenue = sum(inv.total_amount for inv in Invoice.objects.all())

    context = {
        'total_customers': total_customers,
        'total_rooms': total_rooms,
        'total_invoices': total_invoices,
        'total_revenue': total_revenue,
    }
    return render(request, 'core/home.html', context)


def landing(request):
    # Public-facing marketing landing page
    # Allow configuring the embedded Google Maps URL via settings.GUESTHOUSE_GOOGLE_MAP_EMBED
    default_map = 'https://www.google.com/maps?q=Goa,India&output=embed'
    map_embed = getattr(settings, 'GUESTHOUSE_GOOGLE_MAP_EMBED', default_map)
    return render(request, 'core/landing.html', {'hide_navbar': True, 'map_embed_url': map_embed})

# -----------------------------------
# CUSTOMER CRUD
# -----------------------------------
CustomerForm = modelform_factory(Customer, fields='__all__')

def customer_list(request):
    customers = Customer.objects.all().order_by('-created_at')
    return render(request, 'core/customer_list.html', {'customers': customers})

def customer_add(request):
    form = CustomerForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('customer_list')
    return render(request, 'core/customer_form.html', {'form': form, 'title': 'Add Customer'})

def customer_edit(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    form = CustomerForm(request.POST or None, instance=customer)
    if form.is_valid():
        form.save()
        return redirect('customer_list')
    return render(request, 'core/customer_form.html', {'form': form, 'title': 'Edit Customer'})

def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        customer.delete()
        return redirect('customer_list')
    return render(request, 'core/customer_list.html', {'customer': customer})

# -----------------------------------
# ROOM CRUD
# -----------------------------------
RoomForm = modelform_factory(Room, fields='__all__')

def room_list(request):
    rooms = Room.objects.all().order_by('-created_at')
    return render(request, 'core/room_list.html', {'rooms': rooms})

def room_add(request):
    form = RoomForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('room_list')
    return render(request, 'core/room_form.html', {'form': form, 'title': 'Add Room'})

def room_edit(request, pk):
    room = get_object_or_404(Room, pk=pk)
    form = RoomForm(request.POST or None, instance=room)
    if form.is_valid():
        form.save()
        return redirect('room_list')
    return render(request, 'core/room_form.html', {'form': form, 'title': 'Edit Room'})

def room_delete(request, pk):
    room = get_object_or_404(Room, pk=pk)
    if request.method == 'POST':
        room.delete()
        return redirect('room_list')
    return render(request, 'core/room_list.html', {'room': room})

# -----------------------------------
# INVOICE + ITEMS
# -----------------------------------

def generate_invoice_number():
    last_invoice = Invoice.objects.order_by('-id').first()
    if last_invoice:
        last_num = int(last_invoice.invoice_number.split('-')[-1])
        return f"INV-{last_num + 1:05d}"
    return "INV-00001"

@transaction.atomic
def invoice_add(request):
    invoice_form = InvoiceForm(request.POST or None, request.FILES or None)

    # Use explicit prefixes for formsets to keep POST names predictable
    if request.method == 'POST':
        # copy POST so we can inject missing management form fields for members if needed
        post_data = request.POST.copy()
        # ensure items management exists
        if not any(k.startswith('items-') for k in post_data.keys()):
            post_data['items-TOTAL_FORMS'] = '0'
            post_data['items-INITIAL_FORMS'] = '0'
            post_data['items-MIN_NUM_FORMS'] = '0'
            post_data['items-MAX_NUM_FORMS'] = '1000'
        formset = InvoiceItemFormSet(post_data, prefix='items')

        # ensure members management fields are present, otherwise inject zero-count management
        if not any(k.startswith('members-') for k in post_data.keys()):
            post_data['members-TOTAL_FORMS'] = '0'
            post_data['members-INITIAL_FORMS'] = '0'
            post_data['members-MIN_NUM_FORMS'] = '0'
            post_data['members-MAX_NUM_FORMS'] = '1000'

        guest_formset = GuestMemberFormSet(post_data, request.FILES or None, prefix='members')

    else:
        formset = InvoiceItemFormSet(prefix='items')
        guest_formset = GuestMemberFormSet(prefix='members')

    if invoice_form.is_valid() and formset.is_valid() and guest_formset.is_valid():
        invoice = invoice_form.save(commit=False)
        invoice.invoice_number = generate_invoice_number()
        invoice.save()

        # save items
        formset.instance = invoice
        formset.save()

        # save guest members
        guest_formset.instance = invoice
        guest_formset.save()

        # calculate total
        total = sum(item.total for item in invoice.items.all())
        invoice.total_amount = total

        # set total_members from saved guest records
        invoice.total_members = invoice.members.count()
        invoice.save()

        return redirect('invoice_list')

    # if we get here the form had errors — show a helpful message
    if request.method == 'POST':
        messages.error(request, 'Please fix the errors below and try again.')

    return render(request, 'core/invoice_form.html', {
        'invoice_form': invoice_form,
        'formset': formset,
        'guest_formset': guest_formset,
        'title': 'Create Invoice'
    })

def invoice_list(request):
    invoices = Invoice.objects.select_related('customer').order_by('-date')
    return render(request, 'core/invoice_list.html', {'invoices': invoices})

def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    payments = Payment.objects.filter(invoice=invoice)
    total_paid = sum(p.amount_paid for p in payments)
    balance = invoice.total_amount - total_paid

    # food orders related to this invoice
    food_orders = invoice.food_orders.order_by('-ordered_at')

    return render(request, 'core/invoice_detail.html', {
        'invoice': invoice,
        'items': invoice.items.all(),
        'members': invoice.members.all(),
        'payments': payments,
        'total_paid': total_paid,
        'balance': balance,
        'food_orders': food_orders,
    })


# ---------------------
# Food ordering views
# ---------------------
from django.contrib import messages
from .forms import FoodOrderForm, FoodOrderItemFormSet, ServiceRequestForm


def food_menu(request):
    items = FoodItem.objects.filter(available=True).order_by('name')
    # preserve guest mode when ?guest=1 is passed (used for public guest ordering)
    guest_mode = request.GET.get('guest') == '1'
    return render(request, 'core/food_menu.html', {'items': items, 'guest_mode': guest_mode})


@transaction.atomic
def food_order_add(request, invoice_id):
    invoice = get_object_or_404(Invoice, id=invoice_id)
    order = FoodOrder(invoice=invoice)

    if request.method == 'POST':
        form = FoodOrderForm(request.POST, instance=order)
        formset = FoodOrderItemFormSet(request.POST, instance=order)
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            # recalc order total
            order.recalc_total()
            # add items to invoice as InvoiceItem entries
            for item in order.items.all():
                InvoiceItem.objects.create(
                    invoice=invoice,
                    description=item.food.name if item.food else item.food,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                    total=item.total
                )
            # update invoice total
            invoice.total_amount = sum(i.total for i in invoice.items.all())
            invoice.save()
            messages.success(request, 'Food order placed successfully.')
            return redirect('invoice_detail', pk=invoice.id)
    else:
        form = FoodOrderForm(instance=order)
        formset = FoodOrderItemFormSet(instance=order)

    return render(request, 'core/food_order_form.html', {
        'form': form,
        'formset': formset,
        'invoice': invoice,
        'title': 'Create Food Order'
    })


def food_orders_for_invoice(request, invoice_id):
    invoice = get_object_or_404(Invoice, id=invoice_id)
    orders = invoice.food_orders.order_by('-ordered_at')
    return render(request, 'core/food_order_list.html', {'invoice': invoice, 'orders': orders})


def food_orders_pending(request):
    orders = FoodOrder.objects.filter(status='pending').order_by('-ordered_at')
    return render(request, 'core/food_orders_pending.html', {'orders': orders})


# Public facing ordering by room number
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def public_food_order(request):
    """Public endpoint for guests to submit a service request by room number.
    Replaces the previous menu-based public order flow.
    """
    form = ServiceRequestForm(request.POST or None)

    if request.method == 'POST':
        room_no = request.POST.get('room_no', '').strip()
        if not room_no:
            return render(request, 'core/public_order.html', {'form': form, 'error': 'Room number is required.', 'guest_mode': True})

        if form.is_valid():
            guest_name = form.cleaned_data.get('guest_name')
            # attach to invoice if exists, else create a guest invoice placeholder
            invoice = Invoice.objects.filter(room_no=room_no).order_by('-date').first()
            if not invoice:
                email = f'room{room_no}@guest.local'
                customer, _ = Customer.objects.get_or_create(email=email, defaults={'name': guest_name or f'Guest Room {room_no}'})
                invoice = Invoice.objects.create(customer=customer, invoice_number=generate_invoice_number(), room_no=room_no)

            sr = form.save(commit=False)
            sr.invoice = invoice
            sr.room_no = room_no
            sr.created_at = timezone.now()
            sr.save()

            # create a staff notification
            Notification.objects.create(
                service_request=sr,
                message=f"New service request from room {sr.room_no or 'N/A'}: {sr.description[:120]}"
            )

            return redirect('service_request_thanks', request_id=sr.id)
        else:
            return render(request, 'core/public_order.html', {'form': form, 'guest_mode': True})

    return render(request, 'core/public_order.html', {'form': form, 'guest_mode': True})


@csrf_exempt
def public_food_order_menu(request):
    """Public endpoint for guests to order a food item by room number via the menu."""
    food_id = request.GET.get('food_id') or request.POST.get('food_id')
    qty = request.POST.get('quantity', '1')

    food_obj = None
    if food_id:
        try:
            food_obj = FoodItem.objects.get(id=food_id, available=True)
        except FoodItem.DoesNotExist:
            food_obj = None

    if request.method == 'POST':
        room_no = request.POST.get('room_no', '').strip()
        if not room_no:
            return render(request, 'core/public_food_order_menu.html', {'error': 'Room number is required.', 'food': food_obj, 'guest_mode': True})
        if not food_obj:
            return render(request, 'core/public_food_order_menu.html', {'error': 'Selected item is not available.', 'guest_mode': True})
        try:
            quantity = max(1, int(qty))
        except Exception:
            quantity = 1

        invoice = Invoice.objects.filter(room_no=room_no).order_by('-date').first()
        if not invoice:
            email = f'room{room_no}@guest.local'
            customer, _ = Customer.objects.get_or_create(email=email, defaults={'name': f'Guest Room {room_no}'})
            invoice = Invoice.objects.create(customer=customer, invoice_number=generate_invoice_number(), room_no=room_no)

        order = FoodOrder.objects.create(invoice=invoice, status='pending', ordered_at=timezone.now())
        item = FoodOrderItem.objects.create(order=order, food=food_obj, quantity=quantity, unit_price=food_obj.price, total=quantity * food_obj.price)
        order.recalc_total()

        Notification.objects.create(
            service_request=None,
            message=f"New food order from room {room_no}: {food_obj.name} x {quantity} (Order #{order.id})"
        )

        return redirect('public_order_thanks', order_id=order.id)

    return render(request, 'core/public_food_order_menu.html', {'food': food_obj, 'guest_mode': True})


def public_order_thanks(request, order_id):
    order = get_object_or_404(FoodOrder, id=order_id)
    return render(request, 'core/public_order_thanks.html', {'order': order, 'guest_mode': True})


# --------------------
# Service request / token views
# --------------------
from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone
from .forms import ServiceRequestForm
from django.urls import reverse

@staff_member_required
def create_service_token(request, invoice_id):
    invoice = get_object_or_404(Invoice, id=invoice_id)
    # create a token and redirect to token detail
    token = ServiceToken.objects.create(invoice=invoice, room_no=invoice.room_no)
    return redirect('service_token_detail', token=token.token)

@staff_member_required

def service_token_detail(request, token):
    token_obj = get_object_or_404(ServiceToken, token=token)
    token_url = request.build_absolute_uri(reverse('service_request_via_token', args=[str(token_obj.token)]))
    # URL-encode the token URL and use a reliable QR generator (qrserver) as it handles encoded URLs well.
    encoded = quote_plus(token_url)
    qr_src = f"https://api.qrserver.com/v1/create-qr-code/?size=300x300&data={encoded}"
    return render(request, 'core/service_token_detail.html', {'token': token_obj, 'token_url': token_url, 'qr_src': qr_src})

@staff_member_required
def guest_order_qr(request):
    """Show a QR code that links to the public guest order page (/guest/order/)."""
    # make the public guest order URL absolute
    guest_url = request.build_absolute_uri(reverse('public_food_order'))
    encoded = quote_plus(guest_url)
    qr_src = f"https://api.qrserver.com/v1/create-qr-code/?size=300x300&data={encoded}"
    return render(request, 'core/guest_order_qr.html', {'guest_url': guest_url, 'qr_src': qr_src})


@csrf_exempt
def service_request_via_token(request, token):
    token_obj = ServiceToken.objects.filter(token=token, active=True).first()
    if not token_obj or not token_obj.is_valid():
        return render(request, 'core/service_request_form.html', {'error': 'Invalid or expired token.'})

    initial = {'guest_name': '', 'guest_contact': ''}
    if token_obj.invoice:
        initial['guest_name'] = token_obj.invoice.customer.name
    if request.method == 'POST':
        form = ServiceRequestForm(request.POST)
        if form.is_valid():
            sr = form.save(commit=False)
            sr.invoice = token_obj.invoice
            sr.room_no = token_obj.room_no or (token_obj.invoice.room_no if token_obj.invoice else None)
            sr.created_at = timezone.now()
            sr.save()

            # notification
            Notification.objects.create(
                service_request=sr,
                message=f"New service request from room {sr.room_no or 'N/A'}: {sr.description[:120]}"
            )

            return redirect('service_request_thanks', request_id=sr.id)
    else:
        form = ServiceRequestForm(initial=initial)
    return render(request, 'core/service_request_form.html', {'form': form, 'token': token_obj})


def service_request_thanks(request, request_id):
    sr = get_object_or_404(ServiceRequest, id=request_id)
    # Mark guest_mode so the navbar hides staff/admin links for public flows
    return render(request, 'core/service_request_thanks.html', {'sr': sr, 'guest_mode': True})


@staff_member_required
def service_requests_list(request):
    # staff view to list all service requests (or filter by status)
    status = request.GET.get('status')
    qs = ServiceRequest.objects.all().order_by('-created_at')
    if status:
        qs = qs.filter(status=status)
    return render(request, 'core/service_requests_list.html', {'requests': qs, 'status': status})


@staff_member_required
def mark_notification_read(request, pk):
    n = get_object_or_404(Notification, pk=pk)
    n.is_read = True
    n.save()
    next_url = request.GET.get('next')
    if next_url:
        return redirect(next_url)
    return redirect('service_requests_list')




def download_invoice_pdf(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    items = invoice.items.all()
    payments = Payment.objects.filter(invoice=invoice)
    total_paid = sum(p.amount_paid for p in payments)
    balance = invoice.total_amount - total_paid

    context = {
        'invoice': invoice,
        'items': items,
        'members': invoice.members.all(),
        'payments': payments,
        'total_paid': total_paid,
        'balance': balance,
    }

    pdf = render_to_pdf('core/invoice_pdf.html', context)
    filename = f"Invoice_{invoice.invoice_number}.pdf"
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response

# -----------------------------------
# PAYMENT SECTION
# -----------------------------------
PaymentForm = modelform_factory(Payment, fields=['amount_paid', 'payment_method', 'transaction_id'])

@transaction.atomic
def payment_add(request, invoice_id):
    invoice = get_object_or_404(Invoice, id=invoice_id)
    form = PaymentForm(request.POST or None)

    if form.is_valid():
        payment = form.save(commit=False)
        payment.invoice = invoice
        payment.payment_date = timezone.now()
        payment.save()

        total_paid = sum(p.amount_paid for p in Payment.objects.filter(invoice=invoice))
        if total_paid >= invoice.total_amount:
            invoice.paid = True
        invoice.save()
        return redirect('invoice_detail', pk=invoice.id)

    return render(request, 'core/payment_form.html', {'form': form, 'invoice': invoice, 'title': 'Add Payment'})

