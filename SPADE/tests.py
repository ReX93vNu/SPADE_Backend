from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase
from .models import User, Fertilizer, Sensor, Test_Record


@override_settings(DEBUG=True)
class SecurityControlsTestCase(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            username="farmer_a", password="StrongPassword123!", role="Farmer"
        )
        self.user_b = User.objects.create_user(
            username="farmer_b", password="StrongPassword123!", role="Farmer"
        )
        self.global_fert = Fertilizer.objects.create(
            user=None, name="Global Compost", type="Organic", manufacturer_or_source="Preset"
        )
        self.fert_b = Fertilizer.objects.create(
            user=self.user_b, name="User B Compost", type="Organic", manufacturer_or_source="Farm B"
        )
        self.record_b = Test_Record.objects.create(
            user=self.user_b,
            fertilizer=self.fert_b,
            nitrogen_value=120.0,
            phosphorus_value=45.0,
            potassium_value=80.0,
            ph_level=6.8,
        )
        self.sensor = Sensor.objects.create(sensor_type="pH")

    def _auth_as(self, username, password="StrongPassword123!"):
        res = self.client.post(
            "/api/auth/login/",
            {"username": username, "password": password, "device_type": "pi_native"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {res.data['access']}")
        return res.data

    def test_unauthenticated_access_returns_401(self):
        res = self.client.get("/api/test-records/")
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_owner_permissions_return_403(self):
        self._auth_as("farmer_a")
        # Accessing another user's test record -> 403
        res_rec = self.client.get(f"/api/test-records/{self.record_b.record_id}/")
        self.assertEqual(res_rec.status_code, status.HTTP_403_FORBIDDEN)

        # Accessing another user's account -> 403
        res_user = self.client.get(f"/api/users/{self.user_b.user_id}/")
        self.assertEqual(res_user.status_code, status.HTTP_403_FORBIDDEN)

        # Deleting a global preset fertilizer -> 403
        res_fert = self.client.delete(f"/api/fertilizers/{self.global_fert.fertilizer_id}/")
        self.assertEqual(res_fert.status_code, status.HTTP_403_FORBIDDEN)

        # Modifying shared sensor as non-staff -> 403
        res_sensor = self.client.patch(
            f"/api/sensors/{self.sensor.sensor_id}/", {"slope": 1.25}, format="json"
        )
        self.assertEqual(res_sensor.status_code, status.HTTP_403_FORBIDDEN)

    def test_malformed_payloads_return_400(self):
        self._auth_as("farmer_a")
        res = self.client.post(
            "/api/test-records/",
            {
                "fertilizer": str(self.global_fert.fertilizer_id),
                "nitrogen_value": -10,
                "phosphorus_value": 50,
                "potassium_value": 60,
                "ph_level": 19.5,
            },
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("ph_level", res.data)
        self.assertIn("nitrogen_value", res.data)

        # Invalid registration role & weak password -> 400
        self.client.credentials()
        res_reg = self.client.post(
            "/api/auth/register/",
            {"username": "bad!", "password": "123", "role": "superuser"},
            format="json",
        )
        self.assertEqual(res_reg.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("username", res_reg.data)
        self.assertIn("password", res_reg.data)
        self.assertIn("role", res_reg.data)

    def test_account_deletion_cleans_owned_records(self):
        self._auth_as("farmer_b")
        res = self.client.delete(f"/api/users/{self.user_b.user_id}/")
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(User.objects.filter(pk=self.user_b.pk).exists())
        self.assertFalse(Test_Record.objects.filter(pk=self.record_b.pk).exists())
