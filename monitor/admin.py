from django.contrib import admin
from .models import TemperatureRecord, Alarm

admin.site.register(TemperatureRecord)
admin.site.register(Alarm)

