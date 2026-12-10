from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from AppointmentApp.admin import AppointmentInline
from .models import Doctor, Patient, Specialty, User


@admin.register(User)
class CustomUserAdmin(BaseUserAdmin):
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (
            "Informations personnelles",
            {"fields": ("first_name", "last_name", "email")},
        ),
    )


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    ordering = ("name",)


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = (
        "last_name",
        "first_name",
        "license_number",
        "phone",
        "confirmed_duration_today",
    )
    list_filter = ("specialties",)
    search_fields = ("license_number", "last_name", "first_name")
    ordering = ("last_name",)
    filter_horizontal = ("specialties",)
    list_per_page = 25

    fieldsets = (
        (
            "Compte",
            {"fields": ("username", "first_name", "last_name", "email")},
        ),
        (
            "Médecin",
            {"fields": ("phone", "license_number", "specialties")},
        ),
    )

    def get_readonly_fields(self, request, obj=None):
        return ("license_number",) if obj else ()

    @admin.display(description="Durée confirmée aujourd'hui (min)")
    def confirmed_duration_today(self, obj):
        from django.db.models import Sum
        from django.utils import timezone

        total = obj.appointments.filter(
            status="Confirmed",
            appointment_date__date=timezone.localdate(),
        ).aggregate(total=Sum("duration_minutes"))["total"]
        return total or 0


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("last_name", "first_name", "national_id", "phone", "birth_date")
    search_fields = ("last_name", "first_name", "national_id")
    ordering = ("last_name",)
    list_per_page = 25
    inlines = (AppointmentInline,)

    fieldsets = (
        (
            "Compte",
            {"fields": ("username", "first_name", "last_name", "email")},
        ),
        (
            "Patient",
            {"fields": ("phone", "birth_date", "national_id")},
        ),
    )

    def get_readonly_fields(self, request, obj=None):
        return ("national_id",) if obj else ()
