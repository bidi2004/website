from django.urls import path

from .views import (
    notification_list,
    notification_mark_read,
    order_create,
    order_delete,
    order_edit,
    order_list,
)

urlpatterns = [
    path('', order_list, name='order_list'),
    path('create/', order_create, name='order_create'),
    path('<int:pk>/edit/', order_edit, name='order_edit'),
    path('<int:pk>/delete/', order_delete, name='order_delete'),
    path('notifications/', notification_list, name='notification_list'),
    path('notifications/<int:pk>/read/', notification_mark_read, name='notification_mark_read'),
]
