from django.urls import path
from . import views

app_name = 'traceability'

urlpatterns = [
    path('', views.traceability_index, name='index'),
    path('code/<int:order_id>/', views.tracking_code_generate, name='code'),
    path('history/<int:order_id>/', views.tracking_history, name='history'),
    path('search/', views.tracking_search, name='search'),
    path('report/', views.traceability_report, name='report'),
]
