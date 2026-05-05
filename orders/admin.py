from django.contrib import admin
from .models import Order, OrderStatusLog, Notification

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'status', 'customer', 'vehicle', 'create_time')
    list_filter = ('status',)
    search_fields = ('order_number', 'tracking_code')


@admin.register(OrderStatusLog)
class OrderStatusLogAdmin(admin.ModelAdmin):
    list_display = ('order', 'old_status', 'new_status', 'changed_at')
    list_filter = ('old_status', 'new_status')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'order', 'message', 'is_read', 'created_at')
    list_filter = ('is_read',)
