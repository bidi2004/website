
from vehicle.models import Vehicle
from monitor.models import Alarm, TemperatureRecord
from orders.models import Order
from device.models import Device
from django.utils import timezone
from datetime import timedelta

plates = ['LF-A1287', 'LF-C5609', 'LB-K3185', 'LA-L9021', 'LF-M7726', 'LB-R4519', 'LF-T2336']
for vehicle, plate in zip(Vehicle.objects.order_by('id'), plates):
    vehicle.plate_number = plate
    vehicle.save(update_fields=['plate_number'])

now = timezone.now()
for v in Vehicle.objects.all():
    latest = TemperatureRecord.objects.filter(vehicle=v).order_by('-record_time').first()
    if latest:
        latest.record_time = now - timedelta(minutes=v.id * 2)
        latest.is_abnormal = False
        if v.vehicle_type == 'reefer':
            latest.temperature = -1.8
        elif v.vehicle_type == 'truck':
            latest.temperature = 18.6
        else:
            latest.temperature = 10.5
        latest.save(update_fields=['record_time', 'is_abnormal', 'temperature'])

abnormal_specs = {
    'LF-C5609': (5.8, 'temp_high', '????????? 5.8???? -4? ? 0? ????'),
    'LB-R4519': (4.6, 'temp_high', '??????????????????????????'),
    'LF-M7726': (1.5, 'temp_low', '??????????? 1.5???? 5? ? 20? ????'),
}
Alarm.objects.all().delete()
for idx, (plate, (temp, alarm_type, message)) in enumerate(abnormal_specs.items()):
    v = Vehicle.objects.get(plate_number=plate)
    latest = TemperatureRecord.objects.filter(vehicle=v).order_by('-record_time').first()
    if latest:
        latest.temperature = temp
        latest.is_abnormal = True
        latest.record_time = now - timedelta(minutes=idx * 5 + 1)
        latest.save(update_fields=['temperature', 'is_abnormal', 'record_time'])
    order = Order.objects.filter(vehicle=v).order_by('-create_time').first()
    alarm = Alarm.objects.create(vehicle=v, order=order, alarm_type=alarm_type, message=message, is_resolved=False)
    Alarm.objects.filter(pk=alarm.pk).update(create_time=now - timedelta(hours=idx + 1))

for idx, v in enumerate(Vehicle.objects.exclude(plate_number__in=abnormal_specs.keys())[:2], start=1):
    order = Order.objects.filter(vehicle=v).first()
    alarm = Alarm.objects.create(vehicle=v, order=order, alarm_type='humidity_high', message='??????????????', is_resolved=True)
    Alarm.objects.filter(pk=alarm.pk).update(create_time=now - timedelta(hours=idx + 5))

for device, vehicle in zip(Device.objects.order_by('id'), Vehicle.objects.order_by('id')):
    device.name = f'{vehicle.plate_number} ?????'
    device.location = f'{vehicle.plate_number} ???'
    device.save(update_fields=['name', 'location'])

print('FIXED_PLATES_AND_ALARMS')
print(list(Vehicle.objects.values_list('plate_number', 'vehicle_type')))
for a in Alarm.objects.select_related('vehicle').order_by('-create_time'):
    latest = TemperatureRecord.objects.filter(vehicle=a.vehicle).order_by('-record_time').first()
    print(a.vehicle.plate_number, a.alarm_type, latest.temperature if latest else None, a.is_resolved)
