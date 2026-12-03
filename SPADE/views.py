from django.db.models import Q
from rest_framework import viewsets, permissions, generics, mixins
from rest_framework_simplejwt.views import TokenObtainPairView
from .models import User, Session, Fertilizer, Sensor, Test_Record, Calibration_Log
from .serializers import (
    LoginSerializer,
    UserSerializer,
    SessionSerializer,
    FertilizerSerializer,
    SensorSerializer,
    TestRecordSerializer,
    CalibrationLogSerializer,
)


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer
    permission_classes = [permissions.AllowAny]


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff:
            return User.objects.all()
        return User.objects.filter(pk=self.request.user.pk)


class SessionViewSet(viewsets.ModelViewSet):
    queryset = Session.objects.all().order_by("-created_at")
    serializer_class = SessionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Session.objects.filter(user=self.request.user).order_by("-created_at")


class FertilizerViewSet(viewsets.ModelViewSet):
    queryset = Fertilizer.objects.all()
    serializer_class = FertilizerSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Fertilizer.objects.filter(
            Q(user=self.request.user) | Q(user__isnull=True)
        ).order_by("-date_registered")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class SensorViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Sensor.objects.all()
    serializer_class = SensorSerializer
    permission_classes = [permissions.IsAuthenticated]


class TestRecordViewSet(viewsets.ModelViewSet):
    queryset = Test_Record.objects.all().order_by("-timestamp")
    serializer_class = TestRecordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Test_Record.objects.filter(user=self.request.user).order_by("-timestamp")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user, sync_status=True)


class CalibrationLogViewSet(viewsets.ModelViewSet):
    queryset = Calibration_Log.objects.all().order_by("-timestamp")
    serializer_class = CalibrationLogSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Calibration_Log.objects.filter(user=self.request.user).order_by("-timestamp")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)