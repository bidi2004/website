from django.db import models
from users.models import User

class Vehicle(models.Model):
    STATUS_CHOICES = (
        ('idle', '空闲'),
        ('transporting', '运输中'),
        ('maintenance', '维护中'),
    )
    plate_number = models.CharField(max_length=20, unique=True, verbose_name='车牌号')
    vehicle_type = models.CharField(max_length=50, verbose_name='车辆类型')
    capacity = models.FloatField(verbose_name='载重量(吨)', default=0.0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='idle', verbose_name='当前状态')
    driver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'role': 'driver'}, related_name='vehicles', verbose_name='绑定司机')
    dispatcher = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'role': 'dispatcher'}, related_name='managed_vehicles', verbose_name='绑定调度员')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='注册时间')

    class Meta:
        verbose_name = '车辆'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.plate_number

