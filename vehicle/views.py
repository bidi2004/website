from django.shortcuts import render, redirect, get_object_or_404
from .models import Vehicle
from .forms import VehicleForm
from monitor.models import TemperatureRecord
from django.utils import timezone
from datetime import timedelta
import random
from users.decorators import get_business_user, group_required, resolve_user_role


@group_required("admin", "dispatcher", "driver")
def vehicle_list(request):
    role = resolve_user_role(request.user)
    business_user = get_business_user(request.user)
    vehicles = Vehicle.objects.all()
    if role == "dispatcher" and business_user:
        vehicles = vehicles.filter(dispatcher=business_user)
    elif role == "driver" and business_user:
        vehicles = vehicles.filter(driver=business_user)

    return render(request, "vehicle/vehicle_list.html", {"vehicles": vehicles})


@group_required("admin", "dispatcher")
def vehicle_create(request):

    if request.method == "POST":

        form = VehicleForm(request.POST)

        if form.is_valid():
            vehicle = form.save()
            
            # 为新车辆生成初始的温度和位置数据（最近24小时）
            _generate_initial_vehicle_data(vehicle)
            
            return redirect("/vehicle/")

    else:
        form = VehicleForm()

    return render(request, "vehicle/vehicle_create.html", {"form": form})


def _generate_initial_vehicle_data(vehicle):
    """为新建的车辆生成初始温度和位置数据"""
    now = timezone.now()
    
    # 根据车辆类型确定温度范围
    if vehicle.vehicle_type == 'reefer':
        temp_min, temp_max = -4, 0
    elif vehicle.vehicle_type == 'truck':
        temp_min, temp_max = 10, 25
    else:  # van
        temp_min, temp_max = 5, 20
    
    # 城市坐标
    cities_coords = {
        '北京': (39.9042, 116.4074),
        '上海': (31.2304, 121.4737),
        '深圳': (22.5431, 114.0579),
        '杭州': (30.2741, 120.1551),
    }
    
    # 生成最近24小时的温度和位置数据
    for hour in range(24):
        hours_ago = 24 - hour
        record_time = now - timedelta(hours=hours_ago)
        
        # 生成温度数据
        temperature = round(temp_min + random.uniform(0, temp_max - temp_min), 1)
        humidity = round(40 + random.uniform(0, 40), 1)
        
        TemperatureRecord.objects.create(
            vehicle=vehicle,
            temperature=temperature,
            humidity=humidity,
            record_time=record_time
        )
        
        # 生成位置数据
        cities_list = list(cities_coords.keys())
        city = random.choice(cities_list)
        lat, lng = cities_coords[city]
        # 添加随机偏差，使得位置不完全相同
        lat += random.uniform(-0.1, 0.1)
        lng += random.uniform(-0.1, 0.1)
        
        # Location.objects.create(
        #     vehicle=vehicle,
        #     latitude=round(lat, 4),
        #     longitude=round(lng, 4),
        #     record_time=record_time
        # )


@group_required("admin", "dispatcher", "driver")
def vehicle_detail(request, pk):
    """车辆详情查看"""
    vehicle = get_object_or_404(Vehicle, pk=pk)
    role = resolve_user_role(request.user)
    business_user = get_business_user(request.user)
    if role == "driver" and vehicle.driver_id != getattr(business_user, "id", None):
        return render(request, "dashboard/admin_permission_denied.html", status=403)
    if role == "dispatcher" and vehicle.dispatcher_id != getattr(business_user, "id", None):
        return render(request, "dashboard/admin_permission_denied.html", status=403)
    return render(request, "vehicle/vehicle_detail.html", {"vehicle": vehicle})


@group_required("admin", "dispatcher")
def vehicle_edit(request, pk):
    """车辆编辑"""
    vehicle = get_object_or_404(Vehicle, pk=pk)
    
    if request.method == "POST":
        form = VehicleForm(request.POST, instance=vehicle)
        if form.is_valid():
            form.save()
            return redirect(f"/vehicle/{pk}/")
    else:
        form = VehicleForm(instance=vehicle)
    
    return render(request, "vehicle/vehicle_edit.html", {"form": form, "vehicle": vehicle})


@group_required("admin", "dispatcher")
def vehicle_delete(request, pk):
    """车辆删除"""
    vehicle = get_object_or_404(Vehicle, pk=pk)
    
    if request.method == "POST":
        vehicle.delete()
        return redirect("/vehicle/")
    
    return render(request, "vehicle/vehicle_delete.html", {"vehicle": vehicle})
