from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from AccountApp.models import Patient
from accueil.views import book_appointment, cancel_appointment, my_appointments

from .forms import AppointmentCreateForm, AppointmentUpdateForm
from .models import Appointment, Status


class PatientScopeMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Allow a patient to see their own appointments and staff to manage all."""

    def test_func(self):
        patient_id = self.kwargs.get("patient_id")
        return bool(
            patient_id
            and (
                self.request.user.is_staff
                or self.request.user.pk == int(patient_id)
            )
        )


class AppointmentListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = Appointment
    template_name = "AppointmentApp/appointment_list.html"
    context_object_name = "appointments"
    queryset = Appointment.objects.select_related("doctor", "patient")

    def test_func(self):
        return self.request.user.is_staff


class AppointmentStatusListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = Appointment
    template_name = "AppointmentApp/appointment_status_list.html"
    context_object_name = "appointments"
    status_by_slug = {
        "en-attente": Status.PENDING,
        "confirme": Status.CONFIRMED,
        "annule": Status.CANCELLED,
    }

    def test_func(self):
        return self.request.user.is_staff

    def get_queryset(self):
        status = self.status_by_slug.get(self.kwargs["status"])
        if status is None:
            raise Http404("Statut de rendez-vous inconnu.")
        self.status_label = dict(Status.choices)[status]
        return Appointment.objects.filter(status=status).select_related(
            "doctor", "patient"
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["status_label"] = self.status_label
        return context


class AppointmentDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Appointment
    template_name = "AppointmentApp/appointment_detail.html"
    context_object_name = "appointment"
    queryset = Appointment.objects.select_related("doctor", "patient")

    def test_func(self):
        return self.request.user.is_staff


class PatientAppointmentListView(PatientScopeMixin, ListView):
    model = Appointment
    template_name = "Account/RendezVousbyPatient.html"
    context_object_name = "listerendezvous"

    def get_queryset(self):
        self.patient = get_object_or_404(Patient, pk=self.kwargs["patient_id"])
        return Appointment.objects.filter(patient=self.patient).select_related(
            "doctor", "patient"
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["patient"] = self.patient
        return context


class PatientAppointmentDetailView(PatientScopeMixin, DetailView):
    model = Appointment
    template_name = "AppointmentApp/appointment_detail.html"
    context_object_name = "appointment"
    pk_url_kwarg = "rdv_id"

    def get_queryset(self):
        return Appointment.objects.filter(
            patient_id=self.kwargs["patient_id"]
        ).select_related("doctor", "patient")


class AppointmentCreateView(PatientScopeMixin, CreateView):
    model = Appointment
    form_class = AppointmentCreateForm
    template_name = "AppointmentApp/appointment_form.html"

    def form_valid(self, form):
        form.instance.patient = get_object_or_404(
            Patient, pk=self.kwargs["patient_id"]
        )
        form.instance.status = Status.PENDING
        return super().form_valid(form)

    def get_success_url(self):
        return reverse(
            "appointments:patient-appointments",
            kwargs={"patient_id": self.kwargs["patient_id"]},
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Nouveau rendez-vous"
        return context


class AppointmentUpdateView(PatientScopeMixin, UpdateView):
    model = Appointment
    form_class = AppointmentUpdateForm
    template_name = "AppointmentApp/appointment_form.html"

    def get_queryset(self):
        return Appointment.objects.filter(
            patient_id=self.kwargs["patient_id"], status=Status.PENDING
        )

    def get_success_url(self):
        return reverse(
            "appointments:patient-appointments",
            kwargs={"patient_id": self.kwargs["patient_id"]},
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Modifier le rendez-vous"
        return context


class AppointmentDeleteView(PatientScopeMixin, DeleteView):
    model = Appointment
    template_name = "AppointmentApp/appointment_confirm_delete.html"
    context_object_name = "appointment"

    def get_queryset(self):
        return Appointment.objects.filter(patient_id=self.kwargs["patient_id"])

    def get_success_url(self):
        return reverse(
            "appointments:patient-appointments",
            kwargs={"patient_id": self.kwargs["patient_id"]},
        )


@login_required
@require_POST
def cancel_patient_appointment(request, patient_id, rdv_id):
    patient = get_object_or_404(Patient, pk=patient_id)
    if not request.user.is_staff and request.user.pk != patient.pk:
        raise PermissionDenied
    appointment = get_object_or_404(
        Appointment, pk=rdv_id, patient=patient
    )
    if appointment.status != Status.CANCELLED:
        appointment.status = Status.CANCELLED
        appointment.save(update_fields=("status", "updated_at"))
    return redirect(
        "appointments:patient-appointments", patient_id=patient.pk
    )


__all__ = (
    "AppointmentCreateView",
    "AppointmentDeleteView",
    "AppointmentDetailView",
    "AppointmentListView",
    "AppointmentStatusListView",
    "AppointmentUpdateView",
    "PatientAppointmentDetailView",
    "PatientAppointmentListView",
    "book_appointment",
    "cancel_appointment",
    "cancel_patient_appointment",
    "my_appointments",
)
