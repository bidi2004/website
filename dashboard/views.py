from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Avg
from django.utils import timezone
from orders.models import Order
from vehicle.models import Vehicle
from monitor.models import Alarm, TemperatureRecord
import json
from datetime import datetime, timedelta
from users.decorators import get_business_user, resolve_user_role

@login_required(login_url='login')
def dashboard(request):
    role = resolve_user_role(request.user)
    business_user = get_business_user(request.user)
    orders = Order.objects.all()
    vehicles = Vehicle.objects.all()
    if role == "customer" and business_user:
        orders = orders.filter(customer=business_user)
        vehicles = vehicles.none()
    elif role == "driver" and business_user:
        vehicles = vehicles.filter(driver=business_user)
        orders = orders.filter(vehicle__driver=business_user)
    elif role == "dispatcher" and business_user:
        vehicles = vehicles.filter(dispatcher=business_user)
        orders = orders.filter(vehicle__dispatcher=business_user)

    order_count = orders.count()
    vehicle_count = vehicles.count()
    
    # 根据最新温度计算实时告警信息（而不是从Alarm表读取历史告警）
    alarm_count = 0
    alarm_vehicles = []  # 存储有告警的车辆
    online_vehicle_count = 0  # 在线的车辆数（有温度数据的车辆）
    
    for vehicle in vehicles:
        latest_record = TemperatureRecord.objects.filter(
            vehicle=vehicle
        ).order_by('-record_time').first()
        
        if latest_record:
            online_vehicle_count += 1  # 计数在线车辆
            # 根据车辆类型确定目标温度范围
            if vehicle.vehicle_type == 'reefer':
                target_min, target_max = -4, 0
            else:
                target_min, target_max = 10, 25
            
            # 判断是否超出范围
            if latest_record.temperature < target_min or latest_record.temperature > target_max:
                alarm_count += 1
                # 判断是过高还是过低
                if latest_record.temperature < target_min:
                    alarm_type = '温度过低'
                else:
                    alarm_type = '温度过高'
                
                alarm_vehicles.append({
                    'vehicle': vehicle,
                    'temperature': latest_record.temperature,
                    'alarm_type': alarm_type,
                    'target_min': target_min,
                    'target_max': target_max,
                })
        else:
            # 如果没有最新记录，标记为正常
            if vehicle.vehicle_type == 'reefer':
                target_min, target_max = -4, 0
            else:
                target_min, target_max = 10, 25
            
            alarm_vehicles.append({
                'vehicle': vehicle,
                'temperature': None,
                'alarm_type': '无数据',
                'target_min': target_min,
                'target_max': target_max,
            })

    # 从数据库获取真实温度数据（最近24小时每小时一条最新记录的平均）
    hours = []
    temps = []
    current_time = timezone.now()
    
    for i in range(24, 0, -1):
        time = current_time - timedelta(hours=i)
        hours.append(time.strftime('%H:%M'))
        
        # 获取该小时内所有车的最新温度记录（距离该小时最近的）
        # 策略：获取该小时内的所有记录，然后求平均
        records = TemperatureRecord.objects.filter(
            record_time__hour=time.hour,
            record_time__date=time.date()
        )
        
        if records.exists():
            # 如果该小时有数据，求平均
            avg_temp = records.aggregate(Avg('temperature'))['temperature__avg']
            temps.append(round(avg_temp, 2) if avg_temp else 0)
        else:
            # 如果该小时没有数据，找距离最近的前一个小时的数据
            nearby_records = TemperatureRecord.objects.filter(
                record_time__date=time.date(),
                record_time__lte=time + timedelta(hours=1)
            ).order_by('-record_time')[:7]  # 获取最近7条（通常是7辆车的最新记录）
            
            if nearby_records.exists():
                avg_temp = nearby_records.aggregate(Avg('temperature'))['temperature__avg']
                temps.append(round(avg_temp, 2) if avg_temp else 0)
            else:
                temps.append(0)

    chart_data = {
        'hours': json.dumps(hours),
        'temps': json.dumps(temps),
    }

    context = {
        "order_count": order_count,
        "vehicle_count": vehicle_count,
        "online_vehicle_count": online_vehicle_count,  # 新增：在线车辆数
        "alarm_count": alarm_count,
        "alarm_vehicles": alarm_vehicles,  # 传入有告警的车辆列表
        "chart_data": chart_data,
    }

    return render(request, "dashboard/index.html", context)


@login_required(login_url='login')
def admin_permission_check(request):
    """检查管理员权限"""
    if request.user.is_superuser:
        # 如果是超级用户，转向admin
        from django.contrib.admin.sites import site
        return redirect('admin:index')
    else:
        # 如果不是超级用户，显示权限提示
        return render(request, 'dashboard/admin_permission_denied.html')
