from datetime import timedelta

from django.contrib import admin, messages
from django.utils import timezone

from .models import Appointment, Status


class AppointmentDateFilter(admin.SimpleListFilter):
    title = "Date du rendez-vous"
    parameter_name = "date_range"

    def lookups(self, request, model_admin):
        return (
            ("today", "Aujourd'hui"),
            ("week", "Cette semaine"),
            ("upcoming", "À venir"),
        )

    def queryset(self, request, queryset):
        today = timezone.localdate()

        if self.value() == "today":
            return queryset.filter(appointment_date__date=today)

        if self.value() == "week":
            monday = today - timedelta(days=today.weekday())
            sunday = monday + timedelta(days=6)
            return queryset.filter(
                appointment_date__date__range=(monday, sunday)
            )

        if self.value() == "upcoming":
            return queryset.filter(appointment_date__gte=timezone.now())

        return queryset


@admin.action(description="Confirmer les rendez-vous sélectionnés")
def confirm_appointments(modeladmin, request, queryset):
    updated = queryset.exclude(status=Status.CONFIRMED).update(
        status=Status.CONFIRMED
    )
    modeladmin.message_user(
        request, f"{updated} rendez-vous confirmé(s).", messages.SUCCESS
    )


@admin.action(description="Annuler les rendez-vous sélectionnés")
def cancel_appointments(modeladmin, request, queryset):
    updated = queryset.exclude(status=Status.CANCELLED).update(
        status=Status.CANCELLED
    )
    modeladmin.message_user(
        request, f"{updated} rendez-vous annulé(s).", messages.SUCCESS
    )


class AppointmentInline(admin.StackedInline):
    model = Appointment
    extra = 0
    readonly_fields = ("created_at", "updated_at")


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        "appointment_date",
        "doctor",
        "patient",
        "duration_minutes",
        "status",
    )
    list_filter = ("status", "doctor", AppointmentDateFilter)
    search_fields = (
        "patient__last_name",
        "patient__national_id",
        "doctor__last_name",
        "doctor__license_number",
    )
    ordering = ("-appointment_date",)
    readonly_fields = ("created_at", "updated_at")
    autocomplete_fields = ("doctor", "patient")
    list_per_page = 25
    actions = (confirm_appointments, cancel_appointments)

    fieldsets = (
        ("Participants", {"fields": ("doctor", "patient")}),
        (
            "Planification",
            {"fields": ("appointment_date", "duration_minutes", "status")},
        ),
        ("Dossier", {"fields": ("reason", "prescription")}),
        ("Suivi", {"fields": ("created_at", "updated_at")}),
    )
