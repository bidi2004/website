from unittest.mock import patch

from django.contrib.auth.models import Group, User as AuthUser
from django.test import TestCase
from django.urls import reverse


class RoutingViewTests(TestCase):
    def setUp(self):
        self.user = AuthUser.objects.create_user(
            username="dispatcher1",
            password="Dispatcher123!",
        )
        dispatcher_group = Group.objects.create(name="dispatcher")
        self.user.groups.add(dispatcher_group)

    def test_route_page_get(self):
        self.client.login(username="dispatcher1", password="Dispatcher123!")
        resp = self.client.get(reverse("routing:plan"))
        self.assertEqual(resp.status_code, 200)

    @patch("routing.views._osrm_route", return_value=None)
    @patch("routing.views._nominatim_geocode")
    def test_route_post_fallback(self, mocked_geo, _mocked_osrm):
        mocked_geo.side_effect = [("121.4737", "31.2304"), ("121.4479", "37.4638")]
        self.client.login(username="dispatcher1", password="Dispatcher123!")
        resp = self.client.post(
            reverse("routing:plan"),
            {"origin": "上海", "destination": "烟台"},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "路线服务异常")
        self.assertContains(resp, "local")
