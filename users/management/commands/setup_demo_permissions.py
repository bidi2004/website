from django.contrib.auth.models import User as AuthUser
from django.core.management.base import BaseCommand

from orders.models import Order
from users.models import User as BizUser
from vehicle.models import Vehicle


class Command(BaseCommand):
    help = "Bind demo auth accounts to business roles and sample data."

    def handle(self, *args, **options):
        demo_users = {
            "admin": ("admin", "OP Admin", "admin123"),
            "dispatcher1": ("dispatcher", "Demo Dispatcher", "dispatcher123"),
            "driver1": ("driver", "Demo Driver", "driver123"),
            "customer1": ("customer", "Demo Customer", "customer123"),
        }

        for username, (role, company, password) in demo_users.items():
            auth_user, _ = AuthUser.objects.get_or_create(
                username=username,
                defaults={"is_staff": role == "admin"},
            )
            auth_user.set_password(password)
            auth_user.is_active = True
            if role == "admin":
                auth_user.is_staff = True
                auth_user.is_superuser = True
            auth_user.save()
            biz_user, _ = BizUser.objects.get_or_create(
                username=username,
                defaults={
                    "role": role,
                    "company": company,
                    "email": f"{username}@coldsync.local",
                },
            )
            if biz_user.role != role or biz_user.company != company:
                biz_user.role = role
                biz_user.company = company
                biz_user.save(update_fields=["role", "company"])

        admin = AuthUser.objects.filter(username="admin").first()
        if admin:
            updates = []
            if not admin.is_superuser:
                admin.is_superuser = True
                updates.append("is_superuser")
            if not admin.is_staff:
                admin.is_staff = True
                updates.append("is_staff")
            if updates:
                admin.save(update_fields=updates)

        dispatcher = BizUser.objects.get(username="dispatcher1")
        driver = BizUser.objects.get(username="driver1")
        customer = BizUser.objects.get(username="customer1")

        vehicles = list(Vehicle.objects.order_by("id")[:3])
        for vehicle in vehicles:
            vehicle.dispatcher = dispatcher
            vehicle.driver = driver
            vehicle.save(update_fields=["dispatcher", "driver"])

        orders = list(Order.objects.order_by("id")[:6])
        for order in orders:
            order.customer = customer
            if vehicles and order.vehicle_id is None:
                order.vehicle = vehicles[order.id % len(vehicles)]
            order.save(update_fields=["customer", "vehicle", "update_time"])

        self.stdout.write(self.style.SUCCESS("Demo permissions and sample ownership are ready."))
        self.stdout.write(f"driver1 vehicles: {Vehicle.objects.filter(driver=driver).count()}")
        self.stdout.write(f"customer1 orders: {Order.objects.filter(customer=customer).count()}")
