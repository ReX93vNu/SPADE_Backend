from rest_framework import viewsets, permissions, generics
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


class SessionViewSet(viewsets.ModelViewSet):
    queryset = Session.objects.all().order_by('-created_at')
    serializer_class = SessionSerializer
    permission_classes = [permissions.IsAuthenticated]


class FertilizerViewSet(viewsets.ModelViewSet):
    queryset = Fertilizer.objects.all()
    serializer_class = FertilizerSerializer
    permission_classes = [permissions.IsAuthenticated]


class SensorViewSet(viewsets.ModelViewSet):
    queryset = Sensor.objects.all()
    serializer_class = SensorSerializer
    permission_classes = [permissions.IsAuthenticated]


class TestRecordViewSet(viewsets.ModelViewSet):
    queryset = Test_Record.objects.all().order_by('-timestamp')
    serializer_class = TestRecordSerializer
    permission_classes = [permissions.IsAuthenticated]


class CalibrationLogViewSet(viewsets.ModelViewSet):
    queryset = Calibration_Log.objects.all().order_by('-timestamp')
    serializer_class = CalibrationLogSerializer
    permission_classes = [permissions.IsAuthenticated]
