
from orders.models import Order, Notification
from cargo.models import Cargo
from monitor.models import Alarm
from users.models import User
from device.models import Device
from vehicle.models import Vehicle

routes = [
    ('\u70df\u53f0\u798f\u5c71\u51b7\u94fe\u4ed3', '\u9752\u5c9b\u57ce\u9633\u533b\u836f\u5e93'),
    ('\u70df\u53f0\u5f00\u53d1\u533a\u751f\u9c9c\u4e2d\u5fc3', '\u6d4e\u5357\u5386\u57ce\u5546\u8d85\u4ed3'),
    ('\u5a01\u6d77\u6c34\u4ea7\u96c6\u6563\u6e2f', '\u70df\u53f0\u829d\u7f58\u914d\u9001\u7ad9'),
    ('\u9752\u5c9b\u80f6\u5dde\u51b7\u5e93', '\u6f4d\u574a\u9ad8\u65b0\u5206\u62e8\u4e2d\u5fc3'),
    ('\u70df\u53f0\u725f\u5e73\u51b7\u85cf\u5e93', '\u6dc4\u535a\u5f20\u5e97\u5546\u8d85\u4ed3'),
    ('\u70df\u53f0\u83b1\u5c71\u533b\u836f\u4ed3', '\u5317\u4eac\u4ea6\u5e84\u533b\u836f\u51b7\u5e93'),
    ('\u9752\u5c9b\u9ec4\u5c9b\u4fdd\u7a0e\u51b7\u94fe\u4ed3', '\u4e0a\u6d77\u5609\u5b9a\u751f\u9c9c\u4ed3'),
    ('\u70df\u53f0\u84ec\u83b1\u6c34\u4ea7\u57fa\u5730', '\u5357\u4eac\u6c5f\u5b81\u914d\u9001\u7ad9'),
    ('\u6f4d\u574a\u5bff\u5149\u852c\u83dc\u57fa\u5730', '\u70df\u53f0\u829d\u7f58\u5546\u8d85\u4ed3'),
    ('\u6d4e\u5357\u69d0\u836b\u533b\u836f\u5e93', '\u9752\u5c9b\u5e02\u5357\u533b\u9662\u5e93'),
    ('\u70df\u53f0\u9f99\u53e3\u51b7\u94fe\u4ed3', '\u5929\u6d25\u6ee8\u6d77\u5206\u62e8\u4e2d\u5fc3'),
    ('\u9752\u5c9b\u5373\u58a8\u751f\u9c9c\u4ed3', '\u70df\u53f0\u83b1\u5dde\u5546\u8d85\u4ed3'),
]
contact_names = ['\u5f20\u6d69', '\u674e\u5a1c', '\u738b\u78ca', '\u8d75\u654f', '\u5218\u5f3a', '\u9648\u9896']
for idx, order in enumerate(Order.objects.order_by('id')):
    sender, receiver = routes[idx % len(routes)]
    order.sender_address = sender
    order.receiver_address = receiver
    order.sender_name = contact_names[idx % len(contact_names)]
    order.receiver_name = contact_names[(idx + 2) % len(contact_names)]
    order.save(update_fields=['sender_address', 'receiver_address', 'sender_name', 'receiver_name'])

cargo_data = [
    ('\u4e09\u6587\u9c7c\u51b7\u9c9c\u7bb1', '\u6c34\u4ea7\u51b7\u9c9c'),
    ('\u75ab\u82d7\u6052\u6e29\u7bb1', '\u533b\u836f\u5236\u54c1'),
    ('\u84dd\u8393\u4fdd\u9c9c\u7bb1', '\u6c34\u679c\u751f\u9c9c'),
    ('\u4f4e\u6e29\u9178\u5976', '\u4e73\u5236\u54c1'),
    ('\u9884\u5236\u83dc\u51b7\u51bb\u7bb1', '\u51b7\u51bb\u98df\u54c1'),
    ('\u725b\u7f8a\u8089\u51b7\u51bb\u7bb1', '\u8089\u7c7b\u51b7\u51bb'),
]
for idx, cargo in enumerate(Cargo.objects.order_by('id')):
    cargo.name, cargo.cargo_type = cargo_data[idx % len(cargo_data)]
    cargo.save(update_fields=['name', 'cargo_type'])

companies = ['\u70df\u53f0\u4f18\u9c9c\u4f9b\u5e94\u94fe', '\u9752\u5c9b\u5eb7\u745e\u533b\u836f', '\u6d4e\u5357\u57ce\u5e02\u914d\u9001', '\u5a01\u6d77\u6d77\u4ea7\u51b7\u94fe']
for idx, user in enumerate(User.objects.filter(role='customer').order_by('id')):
    user.company = companies[idx % len(companies)]
    user.save(update_fields=['company'])

for device, vehicle in zip(Device.objects.order_by('id'), Vehicle.objects.order_by('id')):
    device.name = f'{vehicle.plate_number} \u6e29\u6e7f\u5ea6\u7ec8\u7aef'
    device.location = f'{vehicle.plate_number} \u51b7\u85cf\u53a2'
    device.save(update_fields=['name', 'location'])

alarm_messages = {
    'LF-C5609': '\u6e29\u5ea6\u8fc7\u9ad8\uff1a\u51b7\u85cf\u8f66\u53a2 5.8\u2103\uff0c\u8d85\u51fa -4\u2103 \u81f3 0\u2103 \u63a7\u5236\u533a\u95f4',
    'LB-R4519': '\u6e29\u5ea6\u8fc7\u9ad8\uff1a\u7ef4\u62a4\u8f66\u8f86\u7ec8\u7aef\u6062\u590d\u540e\u6e29\u5ea6\u5f02\u5e38\uff0c\u8bf7\u68c0\u67e5\u5236\u51b7\u673a\u7ec4',
    'LF-M7726': '\u6e29\u5ea6\u8fc7\u4f4e\uff1a\u5e38\u6e29\u914d\u9001\u8f66\u8f86 1.5\u2103\uff0c\u4f4e\u4e8e 5\u2103 \u81f3 20\u2103 \u63a7\u5236\u533a\u95f4',
}
for alarm in Alarm.objects.select_related('vehicle'):
    alarm.message = alarm_messages.get(alarm.vehicle.plate_number, '\u6e7f\u5ea6\u77ed\u65f6\u504f\u9ad8\uff0c\u5df2\u5b8c\u6210\u590d\u6838\u5904\u7406')
    alarm.save(update_fields=['message'])

for n in Notification.objects.select_related('order'):
    if n.order_id:
        n.message = f'\u8ba2\u5355 {n.order.order_number} \u72b6\u6001\u5df2\u66f4\u65b0\uff0c\u8bf7\u5173\u6ce8\u8fd0\u8f93\u8fdb\u5ea6\u3002'
        n.save(update_fields=['message'])

print('FIXED_CHINESE_FIELDS')
print(list(Order.objects.order_by('id').values_list('order_number', 'sender_address', 'receiver_address')[:5]))
