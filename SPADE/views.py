from django.db import transaction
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


class IsOwnerOrReadOnly(permissions.BasePermission):
    """Allow safe reads on accessible objects; restrict writes/deletes to the owner."""

    message = "You do not have permission to modify or delete this resource."

    def has_object_permission(self, request, view, obj):
        if request.user and request.user.is_staff:
            return True
        if request.method in permissions.SAFE_METHODS:
            owner = getattr(obj, "user", None)
            return owner is None or owner == request.user
        return getattr(obj, "user", None) == request.user


class IsSelfOrAdmin(permissions.BasePermission):
    """Restrict user profile access and deletion to the account owner or staff."""

    message = "You do not have permission to access or modify another user's account."

    def has_object_permission(self, request, view, obj):
        return bool(request.user and (request.user.is_staff or obj.pk == request.user.pk))


class IsAdminOrReadOnly(permissions.BasePermission):
    """Allow authenticated reads on shared sensor metadata; restrict writes to staff."""

    message = "Only administrators can modify shared sensor records."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user.is_staff)


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer
    permission_classes = [permissions.AllowAny]
    throttle_scope = "auth"


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]
    throttle_scope = "auth"


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated, IsSelfOrAdmin]

    def get_queryset(self):
        if self.request.user.is_staff or self.action != "list":
            return User.objects.all()
        return User.objects.filter(pk=self.request.user.pk)

    def perform_destroy(self, instance):
        with transaction.atomic():
            Test_Record.objects.filter(user=instance).delete()
            Calibration_Log.objects.filter(user=instance).delete()
            Fertilizer.objects.filter(user=instance).delete()
            Session.objects.filter(user=instance).delete()
            instance.delete()


class SessionViewSet(viewsets.ModelViewSet):
    queryset = Session.objects.all().order_by("-created_at")
    serializer_class = SessionSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]

    def get_queryset(self):
        if self.action == "list":
            return Session.objects.filter(user=self.request.user).order_by("-created_at")
        return Session.objects.all().order_by("-created_at")


class FertilizerViewSet(viewsets.ModelViewSet):
    queryset = Fertilizer.objects.all()
    serializer_class = FertilizerSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]

    def get_queryset(self):
        if self.action == "list":
            return Fertilizer.objects.filter(
                Q(user=self.request.user) | Q(user__isnull=True)
            ).order_by("-date_registered")
        return Fertilizer.objects.all().order_by("-date_registered")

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
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]


class TestRecordViewSet(viewsets.ModelViewSet):
    queryset = Test_Record.objects.all().order_by("-timestamp")
    serializer_class = TestRecordSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]

    def get_queryset(self):
        if self.action == "list":
            return Test_Record.objects.filter(user=self.request.user).order_by("-timestamp")
        return Test_Record.objects.all().order_by("-timestamp")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user, sync_status=True)


class CalibrationLogViewSet(viewsets.ModelViewSet):
    queryset = Calibration_Log.objects.all().order_by("-timestamp")
    serializer_class = CalibrationLogSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]

    def get_queryset(self):
        if self.action == "list":
            return Calibration_Log.objects.filter(user=self.request.user).order_by("-timestamp")
        return Calibration_Log.objects.all().order_by("-timestamp")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)