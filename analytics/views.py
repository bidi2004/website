import json
from datetime import timedelta

from django.db.models import Count, Sum
from django.shortcuts import render
from django.utils import timezone

from cargo.models import Cargo
from orders.models import Order
from users.decorators import group_required
from vehicle.models import Vehicle


ORDER_STATUS_LABELS = {
    'pending': '待审核',
    'approved': '已审核待分配',
    'transporting': '运输中',
    'delivered': '已送达',
    'completed': '已完成',
    'cancelled': '已取消',
}

ORDER_STATUS_COLORS = {
    'pending': '#FFC107',
    'approved': '#17A2B8',
    'transporting': '#007BFF',
    'delivered': '#28A745',
    'completed': '#28A745',
    'cancelled': '#DC3545',
}


@group_required('admin', 'dispatcher')
def analytics_dashboard(request):
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status='pending').count()
    completed_orders = Order.objects.filter(status='completed').count()

    total_vehicles = Vehicle.objects.count()
    operational_vehicles = Vehicle.objects.filter(status='transporting').count()
    maintenance_vehicles = Vehicle.objects.filter(status='maintenance').count()

    total_cargos = Cargo.objects.count()
    total_quantity = Cargo.objects.aggregate(total=Sum('weight'))['total'] or 0

    days = []
    orders_count = []
    for i in range(6, -1, -1):
        date = timezone.now().date() - timedelta(days=i)
        days.append(date.strftime('%m-%d'))
        orders_count.append(Order.objects.filter(create_time__date=date).count())

    status_data = Order.objects.values('status').annotate(count=Count('id'))
    status_labels = [ORDER_STATUS_LABELS.get(item['status'], item['status']) for item in status_data]
    status_values = [item['count'] for item in status_data]

    return render(
        request,
        'analytics/dashboard.html',
        {
            'total_orders': total_orders,
            'pending_orders': pending_orders,
            'completed_orders': completed_orders,
            'total_vehicles': total_vehicles,
            'operational_vehicles': operational_vehicles,
            'maintenance_vehicles': maintenance_vehicles,
            'total_cargos': total_cargos,
            'total_quantity': round(total_quantity, 2),
            'days': json.dumps(days, ensure_ascii=False),
            'orders_count': json.dumps(orders_count, ensure_ascii=False),
            'status_labels': json.dumps(status_labels, ensure_ascii=False),
            'status_values': json.dumps(status_values, ensure_ascii=False),
            'status_colors': json.dumps(ORDER_STATUS_COLORS, ensure_ascii=False),
        },
    )


@group_required('admin', 'dispatcher')
def order_analysis(request):
    orders = Order.objects.select_related('customer', 'vehicle').order_by('-create_time')
    status_stats = list(orders.values('status').annotate(count=Count('id')))
    customer_stats = orders.values('customer').annotate(count=Count('id')).order_by('-count')[:5]

    return render(
        request,
        'analytics/order_analysis.html',
        {
            'orders': orders[:20],
            'total_orders': orders.count(),
            'status_stats': status_stats,
            'customer_stats': customer_stats,
        },
    )


@group_required('admin', 'dispatcher')
def vehicle_analysis(request):
    vehicles = Vehicle.objects.select_related('driver', 'dispatcher').all()
    return render(
        request,
        'analytics/vehicle_analysis.html',
        {
            'vehicles': vehicles,
            'total_vehicles': vehicles.count(),
            'status_stats': vehicles.values('status').annotate(count=Count('id')),
            'vehicle_type_stats': vehicles.values('vehicle_type').annotate(count=Count('id')),
        },
    )


@group_required('admin', 'dispatcher')
def cargo_analysis(request):
    cargos = Cargo.objects.all()
    return render(
        request,
        'analytics/cargo_analysis.html',
        {
            'cargos': cargos,
            'total_cargos': cargos.count(),
            'type_stats': cargos.values('cargo_type').annotate(count=Count('id'), total_qty=Sum('weight')),
        },
    )
