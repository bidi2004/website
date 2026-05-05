from django.urls import path
from . import views

app_name = 'monitor'

urlpatterns = [
    path('temperature/', views.temperature_monitor, name='temperature'),
    path('temperature/<int:vehicle_id>/', views.vehicle_detail_temperature, name='vehicle_detail'),
    path('alarms/', views.alarm_records, name='alarms'),
    path('location/', views.vehicle_location, name='location'),
]
