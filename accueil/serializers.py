from django.utils import timezone
from rest_framework import serializers

from AccountApp.models import Doctor, Specialty
from AppointmentApp.models import Appointment


class SpecialtySerializer(serializers.ModelSerializer):
    class Meta:
        model = Specialty
        fields = ("id", "name")


class DoctorSerializer(serializers.ModelSerializer):
    specialties = SpecialtySerializer(many=True, read_only=True)

    class Meta:
        model = Doctor
        fields = (
            "id",
            "first_name",
            "last_name",
            "phone",
            "license_number",
            "specialties",
        )


class AppointmentSerializer(serializers.ModelSerializer):
    doctor = serializers.PrimaryKeyRelatedField(queryset=Doctor.objects.all())
    doctor_display = serializers.StringRelatedField(source="doctor", read_only=True)
    patient = serializers.PrimaryKeyRelatedField(read_only=True)
    patient_display = serializers.StringRelatedField(
        source="patient", read_only=True
    )
    status = serializers.CharField(read_only=True)

    class Meta:
        model = Appointment
        fields = (
            "id",
            "doctor",
            "doctor_display",
            "patient",
            "patient_display",
            "appointment_date",
            "duration_minutes",
            "reason",
            "prescription",
            "status",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "patient", "status", "created_at", "updated_at")

    def validate_appointment_date(self, value):
        appointment = self.instance
        if (
            value <= timezone.now()
            and (appointment is None or value != appointment.appointment_date)
        ):
            raise serializers.ValidationError(
                "La date du rendez-vous doit être dans le futur."
            )
        return value
