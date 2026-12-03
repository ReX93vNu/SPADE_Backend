from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    LoginView,
    RegisterView,
    UserViewSet,
    SessionViewSet,
    FertilizerViewSet,
    SensorViewSet,
    TestRecordViewSet,
    CalibrationLogViewSet,
)

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'sessions', SessionViewSet)
router.register(r'fertilizers', FertilizerViewSet)
router.register(r'sensors', SensorViewSet)
router.register(r'test-records', TestRecordViewSet)
router.register(r'calibration-logs', CalibrationLogViewSet)

urlpatterns = [
    path('auth/login/', LoginView.as_view(), name='token_obtain_pair'),
    path('auth/register/', RegisterView.as_view(), name='auth_register'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('', include(router.urls)),
]
