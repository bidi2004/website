from django.urls import path
from .views import vehicle_list, vehicle_create, vehicle_detail, vehicle_edit, vehicle_delete

urlpatterns = [

    path('', vehicle_list, name='vehicle_list'),

    path('create/', vehicle_create, name='vehicle_create'),
    
    path('<int:pk>/', vehicle_detail, name='vehicle_detail'),
    
    path('<int:pk>/edit/', vehicle_edit, name='vehicle_edit'),
    
    path('<int:pk>/delete/', vehicle_delete, name='vehicle_delete'),

]
