
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User, Patient, Doctor, Specialty


@admin.register(User)
class CustomUserAdmin(BaseUserAdmin):
    pass


@admin.register(Patient)
class PatientAdmin(BaseUserAdmin):
    pass


@admin.register(Doctor)
class DoctorAdmin(BaseUserAdmin):
    pass


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    pass
