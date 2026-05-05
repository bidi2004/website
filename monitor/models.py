from django.db import models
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
    alarm_type = models.CharField(max_length=50, verbose_name='报警类型', default='unknown') # 例如: 'temperature_high', 'temperature_low'
    message = models.TextField(verbose_name='报警详情', default='')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='报警时间')
    is_resolved = models.BooleanField(default=False, verbose_name='是否处理')

    class Meta:
        verbose_name = '异常报警'
        verbose_name_plural = verbose_name
