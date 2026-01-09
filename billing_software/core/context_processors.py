from .models import FoodOrder, ServiceRequest, Notification


def pending_orders(request):
    food_count = FoodOrder.objects.filter(status='pending').count()
    food_latest = FoodOrder.objects.filter(status='pending').order_by('-ordered_at')[:5]

    sr_count = ServiceRequest.objects.filter(status='open').count()
    sr_latest = ServiceRequest.objects.filter(status='open').order_by('-created_at')[:5]

    # notifications (unread)
    notif_qs = Notification.objects.filter(is_read=False).order_by('-created_at')[:5]
    notif_count = Notification.objects.filter(is_read=False).count()

    return {
        'pending_orders_count': food_count,
        'pending_orders_latest': food_latest,
        'pending_service_count': sr_count,
        'pending_service_latest': sr_latest,
        'unread_notifications_count': notif_count,
        'latest_notifications': notif_qs,
    }