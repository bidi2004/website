from django.db import models
from orders.models import Order

class Cargo(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='cargos', verbose_name='所属订单', null=True, blank=True)
    name = models.CharField(max_length=100, verbose_name='货物名称', default='未命名')
    cargo_type = models.CharField(max_length=50, verbose_name='货物种类', default='未分类')
    weight = models.FloatField(verbose_name='重量(kg)', default=0.0)
    volume = models.FloatField(verbose_name='体积(m³)', null=True, blank=True)
    req_temp_min = models.FloatField(verbose_name='要求最低温度(℃)', default=0.0)
    req_temp_max = models.FloatField(verbose_name='要求最高温度(℃)', default=25.0)
    shelf_life_days = models.IntegerField(verbose_name='保质期(天)', default=0)

    class Meta:
        verbose_name = '货物'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.name} - {self.order.order_number if self.order else "无订单"}'
