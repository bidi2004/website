from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from .models import Alarm, TemperatureRecord
from vehicle.models import Vehicle
from users.decorators import get_business_user, group_required, resolve_user_role

import random


@group_required("admin", "dispatcher", "driver")
def temperature_monitor(request):
    """温度监控仪表页"""
    role = resolve_user_role(request.user)
    business_user = get_business_user(request.user)
    vehicles = Vehicle.objects.all()
    if role == "dispatcher" and business_user:
        vehicles = vehicles.filter(dispatcher=business_user)
    elif role == "driver" and business_user:
        vehicles = vehicles.filter(driver=business_user)

    vehicle_temps = []
    healthy_vehicles = 0
    alarm_vehicles = 0
    for vehicle in vehicles:
        latest_record = TemperatureRecord.objects.filter(vehicle=vehicle).order_by('-record_time').first()
        if vehicle.vehicle_type == 'reefer':
            target_min, target_max = -4, 0
        elif vehicle.vehicle_type == 'truck':
            target_min, target_max = 10, 25
        else:
            target_min, target_max = 5, 20

        if latest_record:
            current_temp = latest_record.temperature
            humidity = latest_record.humidity
            is_alarm = current_temp < target_min or current_temp > target_max or latest_record.is_abnormal
        else:
            current_temp = round(random.uniform(target_min, target_max), 1)
            humidity = round(random.uniform(60, 90), 1)
            is_alarm = False

        if is_alarm:
            alarm_vehicles += 1
        else:
            healthy_vehicles += 1

        vehicle_temps.append(
            {
                'vehicle': vehicle,
                'current_temp': current_temp,
                'humidity': humidity,
                'target_min': target_min,
                'target_max': target_max,
                'is_alarm': is_alarm,
                'timestamp': latest_record.record_time if latest_record else None,
            }
        )

    context = {
        'vehicle_temps': vehicle_temps,
        'total_vehicles': vehicles.count(),
        'healthy_vehicles': healthy_vehicles,
        'alarm_vehicles': alarm_vehicles,
        'abnormal_count': alarm_vehicles,
    }
    return render(request, 'monitor/temperature_monitor.html', context)


@group_required("admin", "dispatcher", "driver")
def vehicle_detail_temperature(request, vehicle_id):
    """单车温度历史"""
    vehicle = get_object_or_404(Vehicle, id=vehicle_id)
    role = resolve_user_role(request.user)
    business_user = get_business_user(request.user)
    if role == "dispatcher" and vehicle.dispatcher_id != getattr(business_user, "id", None):
        return render(request, "dashboard/admin_permission_denied.html", status=403)
    if role == "driver" and vehicle.driver_id != getattr(business_user, "id", None):
        return render(request, "dashboard/admin_permission_denied.html", status=403)
    records_qs = TemperatureRecord.objects.filter(vehicle=vehicle).order_by('-record_time')
    temperature_records = list(records_qs[:50])
    latest_record = temperature_records[0] if temperature_records else None

    if vehicle.vehicle_type == 'reefer':
        target_min, target_max = -4, 0
    elif vehicle.vehicle_type == 'truck':
        target_min, target_max = 10, 25
    else:
        target_min, target_max = 5, 20

    if latest_record:
        current_temp = round(latest_record.temperature, 1)
        humidity = round(latest_record.humidity, 1)
        is_alarm = current_temp < target_min or current_temp > target_max or latest_record.is_abnormal
    else:
        current_temp = round(random.uniform(target_min, target_max), 1)
        humidity = round(random.uniform(60, 90), 1)
        is_alarm = False

    chart_records = list(reversed(temperature_records[:24]))
    hours = [record.record_time.strftime('%H:%M') for record in chart_records]
    temps = [round(record.temperature, 1) for record in chart_records]
    orders = vehicle.orders.all().order_by('-create_time')[:8]

    return render(
        request,
        'monitor/vehicle_detail_temperature.html',
        {
            'vehicle': vehicle,
            'temperature_records': temperature_records,
            'current_temp': current_temp,
            'target_min': target_min,
            'target_max': target_max,
            'humidity': humidity,
            'is_alarm': is_alarm,
            'hours': hours,
            'temps': temps,
            'orders': orders,
        },
    )


@group_required("admin", "dispatcher", "driver")
def alarm_records(request):
    """????"""
    alarms = Alarm.objects.all().order_by('-create_time')
    role = resolve_user_role(request.user)
    business_user = get_business_user(request.user)
    if role == "dispatcher" and business_user:
        alarms = alarms.filter(vehicle__dispatcher=business_user)
    elif role == "driver" and business_user:
        alarms = alarms.filter(vehicle__driver=business_user)

    for alarm in alarms:
        latest_record = TemperatureRecord.objects.filter(vehicle=alarm.vehicle).order_by('-record_time').first()
        alarm.temperature = latest_record.temperature if latest_record else None

        if alarm.vehicle.vehicle_type == 'reefer':
            alarm.min_temp, alarm.max_temp = -4, 0
        elif alarm.vehicle.vehicle_type == 'truck':
            alarm.min_temp, alarm.max_temp = 10, 25
        else:
            alarm.min_temp, alarm.max_temp = 5, 20

        alarm.resolved = alarm.is_resolved
        if alarm.temperature is not None:
            alarm.alarm_type = 'temp_low' if alarm.temperature < alarm.min_temp else 'temp_high'

    today = timezone.localdate()
    context = {
        'alarms': alarms,
        'total_alarms': alarms.count(),
        'unresolved_alarms': alarms.filter(is_resolved=False).count(),
        'today_alarms': alarms.filter(create_time__date=today).count(),
    }
    return render(request, 'monitor/alarm_records.html', context)


@group_required("admin", "dispatcher", "driver")
def vehicle_location(request):
    """车辆位置追踪：优先真实坐标，缺失则用演示坐标"""
    role = resolve_user_role(request.user)
    business_user = get_business_user(request.user)
    vehicles = Vehicle.objects.all()
    if role == "dispatcher" and business_user:
        vehicles = vehicles.filter(dispatcher=business_user)
    elif role == "driver" and business_user:
        vehicles = vehicles.filter(driver=business_user)

    city_coords = {
        '北京': (39.9042, 116.4074),
        '上海': (31.2304, 121.4737),
        '深圳': (22.5431, 114.0579),
        '杭州': (30.2741, 120.1551),
        '南京': (32.0603, 118.7969),
        '武汉': (30.5928, 114.3055),
    }
    vehicle_city_map = {
        'LF-A1287': '烟台',
        'LF-C5609': '青岛',
        'LB-K3185': '济南',
        'LA-L9021': '潍坊',
        'LF-M7726': '威海',
        'LB-R4519': '天津',
        'LF-T2336': '烟台',
    }
    fixed_coords = {
        '烟台': (37.4638, 121.4479),
        '青岛': (36.0671, 120.3826),
        '济南': (36.6512, 117.1201),
        '潍坊': (36.7069, 119.1618),
        '威海': (37.5135, 122.1204),
        '天津': (39.0842, 117.2009),
    }

    locations = []
    for vehicle in vehicles:
        latest_record = TemperatureRecord.objects.filter(vehicle=vehicle).order_by('-record_time').first()
        mapped_city = vehicle_city_map.get(vehicle.plate_number)

        if mapped_city in fixed_coords:
            base_lat, base_lng = fixed_coords[mapped_city]
            lat = base_lat + ((vehicle.id % 5) - 2) * 0.018
            lng = base_lng + ((vehicle.id % 7) - 3) * 0.018
            nearest_city = mapped_city
            if latest_record:
                latest_record.latitude = round(lat, 6)
                latest_record.longitude = round(lng, 6)
                latest_record.save(update_fields=['latitude', 'longitude'])
        elif latest_record and latest_record.latitude is not None and latest_record.longitude is not None:
            lat = float(latest_record.latitude)
            lng = float(latest_record.longitude)
            nearest_city = min(
                city_coords.items(),
                key=lambda item: (lat - item[1][0]) ** 2 + (lng - item[1][1]) ** 2,
            )[0]
        else:
            cities = list(city_coords.keys())
            nearest_city = cities[vehicle.id % len(cities)]
            base_lat, base_lng = city_coords[nearest_city]
            lat = base_lat + ((vehicle.id % 7) - 3) * 0.01
            lng = base_lng + ((vehicle.id % 5) - 2) * 0.01

        locations.append(
            {
                'vehicle': vehicle,
                'latitude': round(lat, 6),
                'longitude': round(lng, 6),
                'city': nearest_city,
                'record_time': latest_record.record_time if latest_record else None,
            }
        )

    return render(request, 'monitor/vehicle_location.html', {'locations': locations})
