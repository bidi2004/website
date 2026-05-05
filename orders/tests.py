from django.contrib.auth.models import User as AuthUser
from django.test import TestCase
from django.urls import reverse

from users.models import User as CustomUser

from .models import Notification


class NotificationFlowTests(TestCase):
    def setUp(self):
        self.auth_user = AuthUser.objects.create_user(
            username="admin",
            password="admin1234",
            is_staff=True,
        )
        self.recipient = CustomUser.objects.create_user(
            username="driver1",
            password="Driver123!",
            role="driver",
        )

    def test_notification_page_loads_with_legacy_auth_user(self):
        self.client.login(username="admin", password="admin1234")
        resp = self.client.get(reverse("notification_list"))
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(CustomUser.objects.filter(username="admin").exists())

    def test_send_message_to_existing_user(self):
        self.client.login(username="admin", password="admin1234")
        before = Notification.objects.count()
        resp = self.client.post(
            reverse("notification_list"),
            {"recipient_id": self.recipient.pk, "message": "测试通知"},
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Notification.objects.count(), before + 1)
        msg = Notification.objects.latest("id")
        self.assertEqual(msg.user.username, "driver1")
        self.assertEqual(msg.message, "测试通知")
