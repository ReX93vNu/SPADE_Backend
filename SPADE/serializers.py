import math
import re
from datetime import datetime, timezone
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Session, Fertilizer, Sensor, Test_Record, Calibration_Log

ALLOWED_ROLES = {
    "operator",
    "farmer",
    "technician",
    "agricultural technician",
    "farmer / technician",
}


class LoginSerializer(TokenObtainPairSerializer):
    device_type = serializers.CharField(max_length=50, default="pi_native", required=False)

    def validate(self, attrs):
        device_type = attrs.pop("device_type", "pi_native")
        data = super().validate(attrs)

        refresh_obj = RefreshToken(data["refresh"])
        expires_at = datetime.fromtimestamp(refresh_obj["exp"], tz=timezone.utc)

        session = Session.objects.create(
            user=self.user,
            jwt_token=data["refresh"],
            device_type=device_type,
            expires_at=expires_at,
        )

        data["session_id"] = str(session.session_id)
        data["user_id"] = str(self.user.user_id)
        data["username"] = self.user.username
        data["role"] = self.user.role
        return data


class UserSerializer(serializers.ModelSerializer):
    role = serializers.CharField(max_length=50, default="operator", required=False)
    email = serializers.EmailField(required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ["user_id", "username", "email", "password", "role", "created_at"]
        extra_kwargs = {
            "password": {"write_only": True},
            "created_at": {"read_only": True},
        }

    def validate_username(self, value):
        cleaned = value.strip()
        if len(cleaned) < 3 or len(cleaned) > 30:
            raise serializers.ValidationError("Username must be between 3 and 30 characters.")
        if not re.match(r"^[a-zA-Z0-9_.-]+$", cleaned):
            raise serializers.ValidationError(
                "Username may only contain letters, numbers, dots, hyphens, and underscores."
            )
        return cleaned

    def validate_password(self, value):
        validate_password(value)
        return value

    def validate_role(self, value):
        cleaned = value.strip()
        if cleaned.lower() not in ALLOWED_ROLES:
            raise serializers.ValidationError(
                "Invalid role. Allowed values: operator, Farmer, Agricultural Technician."
            )
        return cleaned

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class SessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Session
        fields = "__all__"
        read_only_fields = ["user", "created_at"]


class FertilizerSerializer(serializers.ModelSerializer):
    fertilizer_id = serializers.UUIDField(required=False)

    class Meta:
        model = Fertilizer
        fields = "__all__"
        read_only_fields = ["user", "date_registered"]

    def validate_name(self, value):
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise serializers.ValidationError("Fertilizer name must be at least 2 characters.")
        return cleaned

    def validate_type(self, value):
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise serializers.ValidationError("Fertilizer type must be at least 2 characters.")
        return cleaned


class SensorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sensor
        fields = "__all__"


class TestRecordSerializer(serializers.ModelSerializer):
    record_id = serializers.UUIDField(required=False)
    timestamp = serializers.DateTimeField(required=False)

    class Meta:
        model = Test_Record
        fields = "__all__"
        read_only_fields = ["user"]

    def _validate_nutrient(self, value, label):
        if not math.isfinite(value) or value < 0.0 or value > 10000.0:
            raise serializers.ValidationError(
                f"{label} must be a finite number between 0 and 10000 ppm."
            )
        return value

    def validate_nitrogen_value(self, value):
        return self._validate_nutrient(value, "Nitrogen value")

    def validate_phosphorus_value(self, value):
        return self._validate_nutrient(value, "Phosphorus value")

    def validate_potassium_value(self, value):
        return self._validate_nutrient(value, "Potassium value")

    def validate_ph_level(self, value):
        if not math.isfinite(value) or value < 0.0 or value > 14.0:
            raise serializers.ValidationError("pH level must be between 0.0 and 14.0.")
        return value

    def validate_fertilizer(self, fertilizer):
        request = self.context.get("request")
        if request and fertilizer.user is not None and fertilizer.user != request.user:
            raise serializers.ValidationError("You do not have permission to use this fertilizer.")
        return fertilizer


class CalibrationLogSerializer(serializers.ModelSerializer):
    calibration_id = serializers.UUIDField(required=False)
    timestamp = serializers.DateTimeField(required=False)

    class Meta:
        model = Calibration_Log
        fields = "__all__"
        read_only_fields = ["user"]

    def validate_buffer_solution_used(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Buffer solution used cannot be blank.")
        return cleaned

    def validate_calibrated_slope(self, value):
        if not math.isfinite(value) or value == 0:
            raise serializers.ValidationError("Calibrated slope must be a non-zero finite number.")
        return value