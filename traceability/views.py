from datetime import timedelta
from io import BytesIO
import base64

import qrcode
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from orders.models import Order
from users.decorators import get_business_user, group_required, resolve_user_role


def _visible_orders(request):
    role = resolve_user_role(request.user)
    business_user = get_business_user(request.user)
    orders = Order.objects.all().select_related("customer", "vehicle", "vehicle__driver")
    if role == "customer" and business_user:
        return orders.filter(customer=business_user)
    if role == "driver" and business_user:
        return orders.filter(vehicle__driver=business_user)
    if role == "dispatcher" and business_user:
        return orders.filter(vehicle__dispatcher=business_user)
    return orders


@login_required(login_url='login')
def traceability_index(request):
    orders = _visible_orders(request).order_by('-create_time')
    return render(request, 'traceability/index.html', {'orders': orders[:20]})


@login_required(login_url='login')
def tracking_code_generate(request, order_id):
    order = get_object_or_404(_visible_orders(request), pk=order_id)

    if not order.tracking_code:
        order.save()

    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=8, border=2)
    qr.add_data(f"订单号: {order.order_number}\n溯源码: {order.tracking_code}")
    qr.make(fit=True)

    img = qr.make_image(fill_color='black', back_color='white')
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    qr_code_base64 = base64.b64encode(buffer.getvalue()).decode()

    return render(request, 'traceability/tracking_code.html', {'order': order, 'qr_code': qr_code_base64})


@login_required(login_url='login')
def tracking_history(request, order_id):
    order = get_object_or_404(_visible_orders(request), pk=order_id)
    t0 = order.create_time or timezone.now()

    history = [
        {
            'time': t0.strftime('%Y-%m-%d %H:%M'),
            'event': '订单已创建',
            'location': '系统平台',
            'remark': f'客户: {order.customer.username}',
        },
        {
            'time': (t0 + timedelta(hours=1)).strftime('%Y-%m-%d %H:%M'),
            'event': '订单已审核',
            'location': '调度中心',
            'remark': f'状态: {order.get_status_display()}',
        },
        {
            'time': (t0 + timedelta(hours=2)).strftime('%Y-%m-%d %H:%M'),
            'event': '已分配车辆',
            'location': '调度中心',
            'remark': f"车辆: {order.vehicle.plate_number if order.vehicle else '未分配'}",
        },
        {
            'time': (t0 + timedelta(hours=3)).strftime('%Y-%m-%d %H:%M'),
            'event': '发货出库',
            'location': order.sender_address,
            'remark': '货物开始运输',
        },
        {
            'time': (t0 + timedelta(hours=8)).strftime('%Y-%m-%d %H:%M'),
            'event': '运输途中',
            'location': '在途',
            'remark': '温控状态正常',
        },
        {
            'time': (t0 + timedelta(hours=12)).strftime('%Y-%m-%d %H:%M'),
            'event': '到达目的地',
            'location': order.receiver_address,
            'remark': '等待签收',
        },
    ]

    return render(request, 'traceability/tracking_history.html', {'order': order, 'history': history})


@login_required(login_url='login')
def tracking_search(request):
    order = None
    if request.method == 'POST':
        key = request.POST.get('tracking_code', '').strip()
        orders = _visible_orders(request)
        order = orders.filter(order_number=key).first() or orders.filter(tracking_code=key).first()
    return render(request, 'traceability/tracking_search.html', {'order': order})


@group_required("admin", "dispatcher")
def traceability_report(request):
    total_orders = Order.objects.count()
    tracked_orders = Order.objects.exclude(tracking_code__isnull=True).exclude(tracking_code='').count()
    untracked_orders = total_orders - tracked_orders
    orders = Order.objects.all().order_by('-create_time')[:10]

    return render(
        request,
        'traceability/report.html',
        {
            'total_orders': total_orders,
            'tracked_orders': tracked_orders,
            'untracked_orders': untracked_orders,
            'orders': orders,
        },
    )
