from django.db import models
from users.models import User
from vehicle.models import Vehicle
import uuid


class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', '待审核'),
        ('approved', '已审核待分配'),
        ('transporting', '运输中'),
        ('delivered', '已送达'),
        ('completed', '已完成'),
        ('cancelled', '已取消'),
    )

    order_number = models.CharField(max_length=50, unique=True, verbose_name='订单号')
    tracking_code = models.CharField(max_length=50, unique=True, blank=True, verbose_name='溯源码')
    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'customer'},
        related_name='orders',
        verbose_name='所属客户',
    )
    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders',
        verbose_name='运输车辆',
    )

    sender_name = models.CharField(max_length=100, verbose_name='发货人姓名')
    sender_phone = models.CharField(max_length=20, verbose_name='发货人电话')
    sender_address = models.CharField(max_length=255, verbose_name='发货地址')

    receiver_name = models.CharField(max_length=100, verbose_name='收货人姓名')
    receiver_phone = models.CharField(max_length=20, verbose_name='收货人电话')
    receiver_address = models.CharField(max_length=255, verbose_name='收货地址')

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='订单状态')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    update_time = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '订单'
        verbose_name_plural = verbose_name

    def save(self, *args, **kwargs):
        if not self.tracking_code:
            self.tracking_code = str(uuid.uuid4()).replace('-', '').upper()[:16]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.order_number


class OrderStatusLog(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='status_logs')
    old_status = models.CharField(max_length=20)
    new_status = models.CharField(max_length=20)
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = '订单状态变更'
        verbose_name_plural = verbose_name
        ordering = ['-changed_at']

    def __str__(self):
        return f"{self.order.order_number}: {self.old_status} -> {self.new_status}"


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    sender = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name='sent_notifications',
        null=True,
        blank=True,
        verbose_name='发送人',
    )
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='notifications',
        null=True,
        blank=True,
    )
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = '通知'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}: {self.message[:30]}"
