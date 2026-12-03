import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class User(AbstractUser):
    # username, password, email, and last_login handled automatically by AbstractUser
    user_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.CharField(max_length=50, default="operator")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.username


class Session(models.Model):
    session_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sessions")
    jwt_token = models.TextField()
    device_type = models.CharField(max_length=50)  # e.g., 'pi_native', 'mobile_ios'
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def __str__(self):
        return f"{self.user.username} - {self.device_type}"


class Fertilizer(models.Model):
    fertilizer_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="fertilizers",
        null=True,
        blank=True,
    )
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=100)
    manufacturer_or_source = models.CharField(max_length=255, blank=True, null=True)
    date_registered = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        owner = self.user.username if self.user else "Global"
        return f"{self.name} ({owner})"


class Sensor(models.Model):
    sensor_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sensor_type = models.CharField(max_length=100)  # e.g., 'Nitrogen', 'pH'
    calibration_timestamp = models.DateTimeField(null=True, blank=True)
    slope = models.FloatField(null=True, blank=True)
    intercept = models.FloatField(null=True, blank=True)

    def __str__(self):
        return f"{self.sensor_type} Sensor ({self.sensor_id})"


class Test_Record(models.Model):
    record_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # Using PROTECT ensures you don't lose test data if a user or fertilizer profile is deleted
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name="test_records")
    fertilizer = models.ForeignKey(Fertilizer, on_delete=models.PROTECT, related_name="test_records")

    timestamp = models.DateTimeField(default=timezone.now)
    nitrogen_value = models.FloatField()
    phosphorus_value = models.FloatField()
    potassium_value = models.FloatField()
    ph_level = models.FloatField()

    sync_status = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.fertilizer.name} Record by {self.user.username}"


class Calibration_Log(models.Model):
    calibration_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name="calibrations")
    sensor = models.ForeignKey(Sensor, on_delete=models.CASCADE, related_name="calibrations")

    timestamp = models.DateTimeField(default=timezone.now)
    buffer_solution_used = models.CharField(max_length=255)

    base_slope = models.FloatField()
    base_intercept = models.FloatField()
    calibrated_slope = models.FloatField()
    calibrated_intercept = models.FloatField()
    sensor_health = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.sensor.sensor_type} Calibrated by {self.user.username}"