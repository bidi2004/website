import os

users_model = '''from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', '管理员'),
        ('dispatcher', '调度员'),
        ('driver', '司机'),
        ('customer', '客户'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer', verbose_name='用户角色')
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name='联系电话')
    company = models.CharField(max_length=100, blank=True, null=True, verbose_name='所属公司')

    class Meta:
        verbose_name = '用户'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.username} - {self.get_role_display()}"
'''

vehicle_model = '''from django.db import models
from users.models import User

class Vehicle(models.Model):
    STATUS_CHOICES = (
        ('idle', '空闲'),
        ('transporting', '运输中'),
        ('maintenance', '维护中'),
    )
    plate_number = models.CharField(max_length=20, unique=True, verbose_name='车牌号')
    vehicle_type = models.CharField(max_length=50, verbose_name='车辆类型')
    capacity = models.FloatField(verbose_name='载重量(吨)')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='idle', verbose_name='当前状态')
    driver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'role': 'driver'}, related_name='vehicles', verbose_name='绑定司机')
    dispatcher = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'role': 'dispatcher'}, related_name='managed_vehicles', verbose_name='绑定调度员')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='注册时间')

    class Meta:
        verbose_name = '车辆'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.plate_number
'''

orders_model = '''from django.db import models
from users.models import User
from vehicle.models import Vehicle
import uuid

class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', '待审核'),
        ('approved', '已审核(待分配)'),
        ('transporting', '运输中'),
        ('delivered', '已送达'),
        ('completed', '已完成'),
        ('cancelled', '已取消'),
    )
    order_number = models.CharField(max_length=50, unique=True, verbose_name='订单号')
    tracking_code = models.CharField(max_length=50, unique=True, blank=True, verbose_name='溯源码')
    customer = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'customer'}, related_name='orders', verbose_name='所属客户')
    vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders', verbose_name='运输车辆')
    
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
            self.tracking_code = str(uuid.uuid4()).replace("-", "").upper()[:16]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.order_number
'''

cargo_model = '''from django.db import models
from orders.models import Order

class Cargo(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='cargos', verbose_name='所属订单')
    name = models.CharField(max_length=100, verbose_name='货物名称')
    cargo_type = models.CharField(max_length=50, verbose_name='货物种类')
    weight = models.FloatField(verbose_name='重量(kg)')
    volume = models.FloatField(verbose_name='体积(m3)', null=True, blank=True)
    req_temp_min = models.FloatField(verbose_name='要求最低温度(℃)')
    req_temp_max = models.FloatField(verbose_name='要求最高温度(℃)')
    shelf_life_days = models.IntegerField(verbose_name='保质期(天)')

    class Meta:
        verbose_name = '货物'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.name} - {self.order.order_number}"
'''

monitor_model = '''from django.db import models
from vehicle.models import Vehicle
from orders.models import Order

class TemperatureRecord(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='temp_records', verbose_name='关联车辆')
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True, blank=True, related_name='temp_records', verbose_name='关联订单')
    temperature = models.FloatField(verbose_name='当前温度(℃)')
    humidity = models.FloatField(verbose_name='当前湿度(%)')
    longitude = models.DecimalField(max_digits=10, decimal_places=6, null=True, blank=True, verbose_name='经度')
    latitude = models.DecimalField(max_digits=10, decimal_places=6, null=True, blank=True, verbose_name='纬度')
    record_time = models.DateTimeField(auto_now_add=True, verbose_name='记录时间')
    is_abnormal = models.BooleanField(default=False, verbose_name='是否异常')

    class Meta:
        verbose_name = '温控/定位记录'
        verbose_name_plural = verbose_name

class Alarm(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, verbose_name='关联车辆')
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='关联订单')
    alarm_type = models.CharField(max_length=50, verbose_name='报警类型') # 例如: 'temperature_high', 'temperature_low'
    message = models.TextField(verbose_name='报警详情')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='报警时间')
    is_resolved = models.BooleanField(default=False, verbose_name='是否处理')

    class Meta:
        verbose_name = '异常报警'
        verbose_name_plural = verbose_name
'''

files = {
    'users/models.py': users_model,
    'vehicle/models.py': vehicle_model,
    'orders/models.py': orders_model,
    'cargo/models.py': cargo_model,
    'monitor/models.py': monitor_model,
}

for filepath, content in files.items():
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
        print(f"Written: {filepath}")
