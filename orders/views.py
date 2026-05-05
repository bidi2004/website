from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import OrderForm
from .models import Notification, Order
from users.models import User as CustomUser
from users.user_mapping import get_or_create_custom_user
from users.decorators import get_business_user, group_required, resolve_user_role


@login_required(login_url="login")
def order_list(request):
    role = resolve_user_role(request.user)
    business_user = get_business_user(request.user)
    orders = Order.objects.all().select_related("customer", "vehicle", "vehicle__driver")
    if role == "customer" and business_user:
        orders = orders.filter(customer=business_user)
    elif role == "driver" and business_user:
        orders = orders.filter(vehicle__driver=business_user)
    return render(request, "orders/order_list.html", {"orders": orders})


@group_required("admin", "dispatcher", "customer")
def order_create(request):
    role = resolve_user_role(request.user)
    business_user = get_business_user(request.user)
    if request.method == "POST":
        post_data = request.POST.copy()
        if role == "customer" and business_user:
            post_data["customer"] = str(business_user.pk)
            post_data["vehicle"] = ""
            post_data["status"] = "pending"
        form = OrderForm(post_data)
        if role == "customer" and business_user:
            form.fields["customer"].queryset = CustomUser.objects.filter(pk=business_user.pk)
            form.fields["vehicle"].queryset = form.fields["vehicle"].queryset.none()
        if form.is_valid():
            order = form.save(commit=False)
            if role == "customer" and business_user:
                order.customer = business_user
                order.vehicle = None
                order.status = "pending"
            order.save()
            return redirect("order_list")
    else:
        form = OrderForm()
    if role == "customer" and business_user:
        form.fields["customer"].queryset = CustomUser.objects.filter(pk=business_user.pk)
        form.fields["customer"].initial = business_user
        form.fields["customer"].disabled = True
        form.fields["vehicle"].queryset = form.fields["vehicle"].queryset.none()
        form.fields["vehicle"].disabled = True
        form.fields["status"].initial = "pending"
        form.fields["status"].disabled = True
    return render(request, "orders/order_create.html", {"form": form})


@group_required("admin", "dispatcher")
def order_edit(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == "POST":
        form = OrderForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            return redirect("order_list")
    else:
        form = OrderForm(instance=order)
    return render(request, "orders/order_edit.html", {"form": form, "order": order})


@group_required("admin", "dispatcher")
def order_delete(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == "POST":
        order.delete()
        return redirect("order_list")
    return render(request, "orders/order_delete.html", {"order": order})


@login_required(login_url="login")
def notification_list(request):
    custom_user = get_or_create_custom_user(request.user)
    if request.method == "POST":
        recipient_id = request.POST.get("recipient_id")
        message_text = (request.POST.get("message") or "").strip()

        if not recipient_id or not message_text:
            messages.error(request, "请选择接收人并填写消息内容。")
            return redirect("notification_list")

        recipient = CustomUser.objects.filter(pk=recipient_id).first()
        if not recipient:
            messages.error(request, "接收人不存在。")
            return redirect("notification_list")

        Notification.objects.create(
            user=recipient,
            sender=custom_user,
            message=message_text,
        )
        messages.success(request, f"已发送给 {recipient.username}。")
        return redirect("notification_list")

    notifications = Notification.objects.filter(user=custom_user).select_related("order", "sender")
    sent_notifications = Notification.objects.filter(sender=custom_user).select_related("user")
    recipients = CustomUser.objects.exclude(username=custom_user.username).order_by("username")
    return render(
        request,
        "orders/notifications.html",
        {
            "notifications": notifications,
            "sent_notifications": sent_notifications,
            "recipients": recipients,
        },
    )


@login_required(login_url="login")
def notification_mark_read(request, pk):
    custom_user = get_or_create_custom_user(request.user)
    item = get_object_or_404(Notification, pk=pk, user=custom_user)
    item.is_read = True
    item.save(update_fields=["is_read"])
    return redirect("notification_list")
