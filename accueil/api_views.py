from rest_framework import permissions, viewsets
from rest_framework.exceptions import PermissionDenied

from AccountApp.models import Doctor, Patient, Specialty
from AppointmentApp.models import Appointment, Status

from .serializers import (
    AppointmentSerializer,
    DoctorSerializer,
    SpecialtySerializer,
)


class SpecialtyViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Specialty.objects.order_by("name")
    serializer_class = SpecialtySerializer
    permission_classes = (permissions.AllowAny,)


class DoctorViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Doctor.objects.prefetch_related("specialties").order_by(
        "last_name", "first_name"
    )
    serializer_class = DoctorSerializer
    permission_classes = (permissions.AllowAny,)


class AppointmentViewSet(viewsets.ModelViewSet):
    serializer_class = AppointmentSerializer
    permission_classes = (permissions.IsAuthenticated,)
    queryset = Appointment.objects.select_related("doctor", "patient")

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Appointment.objects.none()
        try:
            patient = user.patient
        except Patient.DoesNotExist:
            return Appointment.objects.none()
        return Appointment.objects.filter(patient=patient).select_related(
            "doctor", "patient"
        )

    def perform_create(self, serializer):
        try:
            patient = self.request.user.patient
        except Patient.DoesNotExist as exc:
            raise PermissionDenied(
                "Un dossier patient est nécessaire pour créer un rendez-vous."
            ) from exc
        serializer.save(patient=patient, status=Status.PENDING)
