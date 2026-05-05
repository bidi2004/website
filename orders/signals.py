from django.conf import settings
from django.core.mail import send_mail
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver

from .models import Order, OrderStatusLog, Notification


@receiver(pre_save, sender=Order)
def log_order_status_change(sender, instance, **kwargs):
    if not instance.pk:
        return
    previous_status = (
        Order.objects.filter(pk=instance.pk)
        .values_list('status', flat=True)
        .first()
    )
    instance._previous_status = previous_status
    if previous_status and previous_status != instance.status:
        OrderStatusLog.objects.create(
            order=instance,
            old_status=previous_status,
            new_status=instance.status,
        )


def _safe_send_mail(subject, message, recipient_list):
    if not recipient_list:
        return
    if not getattr(settings, 'EMAIL_HOST', '') and not getattr(settings, 'EMAIL_BACKEND', ''):
        return
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', None),
            recipient_list=recipient_list,
            fail_silently=True,
        )
    except Exception:
        pass


@receiver(post_save, sender=Order)
def notify_order_status_change(sender, instance, created, **kwargs):
    if created:
        return
    previous_status = getattr(instance, '_previous_status', None)
    if not previous_status or previous_status == instance.status:
        return

    status_map = dict(Order.STATUS_CHOICES)
    previous_display = status_map.get(previous_status, previous_status)
    current_display = status_map.get(instance.status, instance.status)
    message = f'订单 {instance.order_number} 状态变更：{previous_display} -> {current_display}'
    recipients = []

    if instance.customer_id:
        Notification.objects.create(user=instance.customer, order=instance, message=message)
        if instance.customer.email:
            recipients.append(instance.customer.email)

    if instance.vehicle_id:
        if instance.vehicle.dispatcher_id:
            Notification.objects.create(user=instance.vehicle.dispatcher, order=instance, message=message)
            if instance.vehicle.dispatcher.email:
                recipients.append(instance.vehicle.dispatcher.email)
        if instance.vehicle.driver_id:
            Notification.objects.create(user=instance.vehicle.driver, order=instance, message=message)
            if instance.vehicle.driver.email:
                recipients.append(instance.vehicle.driver.email)

    _safe_send_mail('订单状态变更通知', message, recipients)
