from django.contrib import admin
from .models import Appointment


class AppointmentInline(admin.StackedInline):
    model = Appointment
    extra = 0


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        'appointment_date',
        'doctor',
        'patient',
        'duration_minutes',
        'status',
    )

    list_filter = ('status', 'doctor')

    search_fields = (
        'patient__last_name',
        'patient__national_id',
        'doctor__last_name',
        'doctor__license_number',
    )

    ordering = ('-appointment_date',)

    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Participants', {
            'fields': ('doctor', 'patient')
        }),
        ('Planification', {
            'fields': ('appointment_date', 'duration_minutes', 'status')
        }),
        ('Dossier', {
            'fields': ('reason', 'prescription')
        }),
        ('Suivi', {
            'fields': ('created_at', 'updated_at')
        }),
    )