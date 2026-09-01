from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Session, Fertilizer, Sensor, Test_Record, Calibration_Log

# Registering the Custom User model with Django's built-in UserAdmin
# This ensures passwords are hashed properly if you edit them in the admin panel
admin.site.register(User, UserAdmin)

# Registering all your other hardware and data tables
admin.site.register(Session)
admin.site.register(Fertilizer)
admin.site.register(Sensor)
admin.site.register(Test_Record)
admin.site.register(Calibration_Log)
