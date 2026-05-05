from django.urls import path
from . import views

app_name = 'routing'

urlpatterns = [
    path('', views.route_plan, name='plan'),
]
