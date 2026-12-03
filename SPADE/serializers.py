from datetime import datetime, timezone
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Session, Fertilizer, Sensor, Test_Record, Calibration_Log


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