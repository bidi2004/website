
from users.models import User
from vehicle.models import Vehicle
from monitor.models import TemperatureRecord
from decimal import Decimal
from django.utils import timezone
from datetime import timedelta

names = {
    'op_admin': ('\u7cfb\u7edf\u7ba1\u7406\u5458', 'admin'),
    'dispatcher01': ('\u738b\u8c03\u5ea6', 'dispatcher'),
    'dispatcher02': ('\u674e\u8c03\u5ea6', 'dispatcher'),
    'driver01': ('\u5f20\u53f8\u673a', 'driver'),
    'driver02': ('\u8d75\u53f8\u673a', 'driver'),
    'driver03': ('\u5218\u53f8\u673a', 'driver'),
    'driver04': ('\u9648\u53f8\u673a', 'driver'),
    'customer01': ('\u70df\u53f0\u751f\u9c9c\u4ed3', 'customer'),
    'customer02': ('\u9752\u5c9b\u533b\u836f\u4ed3', 'customer'),
    'customer03': ('\u6d4e\u5357\u5546\u8d85\u4ed3', 'customer'),
    'customer04': ('\u5a01\u6d77\u6c34\u4ea7\u4ed3', 'customer'),
}
for username, (first_name, role) in names.items():
    u = User.objects.filter(username=username).first()
    if u:
        u.first_name = first_name
        u.last_name = ''
        u.role = role
        u.save(update_fields=['first_name', 'last_name', 'role'])

# Legacy short users if they are still used anywhere.
legacy = {
    'dispatcher1': '\u5907\u7528\u8c03\u5ea6',
    'driver1': '\u5907\u7528\u53f8\u673a',
    'customer1': '\u5907\u7528\u5ba2\u6237',
}
for username, first_name in legacy.items():
    u = User.objects.filter(username=username).first()
    if u:
        u.first_name = first_name
        u.last_name = ''
        u.save(update_fields=['first_name', 'last_name'])

coords = {
    'LF-A1287': ('\u70df\u53f0', 37.4638, 121.4479),
    'LF-C5609': ('\u9752\u5c9b', 36.0671, 120.3826),
    'LB-K3185': ('\u6d4e\u5357', 36.6512, 117.1201),
    'LA-L9021': ('\u6f4d\u574a', 36.7069, 119.1618),
    'LF-M7726': ('\u5a01\u6d77', 37.5135, 122.1204),
    'LB-R4519': ('\u5929\u6d25', 39.0842, 117.2009),
    'LF-T2336': ('\u70df\u53f0', 37.4638, 121.4479),
}
now = timezone.now()
for idx, v in enumerate(Vehicle.objects.order_by('id')):
    city, lat, lng = coords[v.plate_number]
    lat = lat + ((idx % 3) - 1) * 0.025
    lng = lng + ((idx % 4) - 1.5) * 0.025
    rec = TemperatureRecord.objects.filter(vehicle=v).order_by('-record_time').first()
    if rec:
        rec.latitude = Decimal(str(round(lat, 6)))
        rec.longitude = Decimal(str(round(lng, 6)))
        rec.record_time = now - timedelta(minutes=idx + 1)
        rec.save(update_fields=['latitude', 'longitude', 'record_time'])

print('FIXED_USERS_MONITOR_LOCATION')
print(list(Vehicle.objects.values_list('plate_number','driver__first_name','dispatcher__first_name')))
print(list(TemperatureRecord.objects.select_related('vehicle').order_by('-record_time').values_list('vehicle__plate_number','temperature','humidity','latitude','longitude')[:7]))
