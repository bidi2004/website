from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('', views.analytics_dashboard, name='dashboard'),
    path('orders/', views.order_analysis, name='orders'),
    path('vehicles/', views.vehicle_analysis, name='vehicles'),
    path('cargos/', views.cargo_analysis, name='cargos'),
]
