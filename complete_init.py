#!/usr/bin/env python
"""
完整的系统初始化脚本
包括：车辆、货物、订单、温度、位置、告警
"""
import os
import sys
import django
from datetime import datetime, timedelta
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'coldchain.settings')
django.setup()

from vehicle.models import Vehicle
from cargo.models import Cargo
from orders.models import Order
from monitor.models import TemperatureRecord, Location, Alarm
from django.utils import timezone

print("=" * 60)
print("冷链系统完整初始化")
print("=" * 60)

# 数据配置
vehicles_data = [
    {'plate_number': '京A·00001', 'vehicle_type': 'reefer', 'driver_name': '司机1', 'status': 'working'},
    {'plate_number': '京A·00002', 'vehicle_type': 'truck', 'driver_name': '司机2', 'status': 'working'},
    {'plate_number': '沪B·11111', 'vehicle_type': 'van', 'driver_name': '司机3', 'status': 'idle'},
    {'plate_number': '粤C·22222', 'vehicle_type': 'reefer', 'driver_name': '司机4', 'status': 'working'},
    {'plate_number': '浙D·33333', 'vehicle_type': 'truck', 'driver_name': '司机5', 'status': 'repair'},
    {'plate_number': '苏E·44444', 'vehicle_type': 'van', 'driver_name': '司机6', 'status': 'idle'},
    {'plate_number': '浙D·55555', 'vehicle_type': 'reefer', 'driver_name': '司机7', 'status': 'working'},
    {'plate_number': '皖K·12345', 'vehicle_type': 'truck', 'driver_name': '司机8', 'status': 'working'},
]

cargo_types = {
    'reefer': [
        {'name': '冷冻肉类', 'type': 'meat', 'temp_min': -20, 'temp_max': -10, 'qty': 1000, 'unit': '吨'},
        {'name': '冷冻食品', 'type': 'frozen', 'temp_min': -15, 'temp_max': -5, 'qty': 800, 'unit': '吨'},
    ],
    'truck': [
        {'name': '食品商品', 'type': 'goods', 'temp_min': 5, 'temp_max': 15, 'qty': 5000, 'unit': '吨'},
        {'name': '新鲜水果', 'type': 'fresh', 'temp_min': 2, 'temp_max': 10, 'qty': 2000, 'unit': '吨'},
    ],
    'van': [
        {'name': '冰制品', 'type': 'ice', 'temp_min': -30, 'temp_max': -20, 'qty': 500, 'unit': '吨'},
        {'name': '新鲜蔬菜', 'type': 'fresh', 'temp_min': 0, 'temp_max': 8, 'qty': 1500, 'unit': '吨'},
    ]
}

cities = {
    '北京': (39.9042, 116.4074),
    '上海': (31.2304, 121.4737),
    '深圳': (22.5431, 114.0579),
    '杭州': (30.2741, 120.1551),
}

now = timezone.now()

# 1. 创建/更新车辆
print("\n[1/6] 创建车辆数据...")
Vehicle.objects.all().delete()
for v_data in vehicles_data:
    Vehicle.objects.create(**v_data)
print(f"✅ 创建了{Vehicle.objects.count()}辆车")

# 2. 创建货物和订单
print("[2/6] 创建货物和订单数据...")
Cargo.objects.all().delete()
Order.objects.all().delete()

for vehicle in Vehicle.objects.all():
    vehicle_cargo_types = cargo_types.get(vehicle.vehicle_type, cargo_types['truck'])
    
    for i, cargo_data in enumerate(vehicle_cargo_types):
        cargo = Cargo.objects.create(
            goods_name=cargo_data['name'],
            goods_type=cargo_data['type'],
            quantity=cargo_data['qty'],
            unit=cargo_data['unit'],
            temperature_min=cargo_data['temp_min'],
            temperature_max=cargo_data['temp_max'],
            humidity_min=30,
            humidity_max=90,
            description=f'{vehicle.plate_number}运输的{cargo_data["name"]}'
        )
        
        order_number = f"ORD{now.strftime('%Y%m%d')}{vehicle.id:02d}{i:02d}"
        status_options = ['pending', 'approved', 'in_progress', 'in_transit', 'delivered', 'completed']
        
        Order.objects.create(
            order_number=order_number,
            customer=f'客户{vehicle.id}',
            cargo=cargo,
            vehicle=vehicle,
            origin='北京',
            destination='上海',
            status=random.choice(status_options),
            tracking_code=f"TRACK{vehicle.id:02d}{i:02d}",
            create_time=now - timedelta(days=random.randint(0, 5))
        )

print(f"✅ 创建了{Cargo.objects.count()}个货物")
print(f"✅ 创建了{Order.objects.count()}个订单")

# 3. 创建温度记录
print("[3/6] 创建温度记录数据...")
TemperatureRecord.objects.all().delete()

for vehicle in Vehicle.objects.all():
    if vehicle.vehicle_type == 'reefer':
        temp_min, temp_max = -4, 0
    elif vehicle.vehicle_type == 'truck':
        temp_min, temp_max = 10, 25
    else:
        temp_min, temp_max = 5, 20
    
    for hour in range(24):
        hours_ago = 24 - hour
        record_time = now - timedelta(hours=hours_ago)
        temperature = round(temp_min + random.uniform(0, temp_max - temp_min), 1)
        humidity = round(40 + random.uniform(0, 40), 1)
        
        TemperatureRecord.objects.create(
            vehicle=vehicle,
            temperature=temperature,
            humidity=humidity,
            record_time=record_time
        )

print(f"✅ 创建了{TemperatureRecord.objects.count()}条温度记录")

# 4. 创建位置记录
print("[4/6] 创建位置记录数据...")
Location.objects.all().delete()

for vehicle in Vehicle.objects.all():
    city_name, (base_lat, base_lon) = random.choice(list(cities.items()))
    
    for hour in range(24):
        hours_ago = 24 - hour
        record_time = now - timedelta(hours=hours_ago)
        
        latitude = base_lat + random.uniform(-0.1, 0.1)
        longitude = base_lon + random.uniform(-0.1, 0.1)
        
        Location.objects.create(
            vehicle=vehicle,
            latitude=latitude,
            longitude=longitude,
            record_time=record_time
        )

print(f"✅ 创建了{Location.objects.count()}条位置记录")

# 5. 创建告警
print("[5/6] 创建告警数据...")
Alarm.objects.all().delete()

Alarm.objects.create(
    vehicle=Vehicle.objects.first(),
    temperature=-26,
    alarm_type='temp_low',
    min_temp=10,
    max_temp=25,
    resolved=False,
    create_time=now
)
Alarm.objects.create(
    vehicle=Vehicle.objects.all()[1] if Vehicle.objects.count() > 1 else Vehicle.objects.first(),
    temperature=28,
    alarm_type='temp_high',
    min_temp=10,
    max_temp=25,
    resolved=False,
    create_time=now
)

print(f"✅ 创建了{Alarm.objects.count()}条告警")

# 6. 数据验证
print("\n[6/6] 数据验证...")
print("\n=== 车辆-货物-订单关联情况 ===")
for vehicle in Vehicle.objects.all()[:3]:
    orders = Order.objects.filter(vehicle=vehicle)
    cargos = Cargo.objects.all()[:2]  # 简化显示
    print(f"\n{vehicle.plate_number} ({vehicle.get_status_display()}):")
    print(f"  订单数: {orders.count()}")
    for order in orders[:2]:
        if order.cargo:
            print(f"    - {order.order_number}: {order.cargo.goods_name} ({order.get_status_display()})")

print("\n=== 数据库统计 ===")
print(f"车辆总数: {Vehicle.objects.count()}")
print(f"货物总数: {Cargo.objects.count()}")
print(f"订单总数: {Order.objects.count()}")
print(f"温度记录: {TemperatureRecord.objects.count()}")
print(f"位置记录: {Location.objects.count()}")
print(f"告警记录: {Alarm.objects.count()}")

print("\n" + "=" * 60)
print("✅ 初始化完成！")
print("=" * 60)
print("\n登录凭证: demo / demo1234")
print("访问地址: http://localhost:8000")
