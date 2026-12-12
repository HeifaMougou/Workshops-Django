from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from AppointmentApp.models import Appointment
from .forms import DoctorCreateForm, DoctorForm
from .models import Doctor, Patient, Specialty


def homePage(request, name):
    return HttpResponse(f"Bonjour {name} !")


def listDoctors(request):
    doctors = Doctor.objects.prefetch_related("specialties").order_by("username")
    return render(request, "Account/listDoctors.html", {"doctors": doctors})


class ListDoctorView(ListView):
    model = Doctor
    template_name = "Account/listeDoctors.html"
    context_object_name = "doctors"
    queryset = Doctor.objects.prefetch_related("specialties").order_by("username")


class ListPatientView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = Patient
    template_name = "Account/listPatients.html"
    context_object_name = "patients"
    queryset = Patient.objects.order_by("last_name", "first_name")

    def test_func(self):
        return self.request.user.is_staff


class DoctorDetailView(DetailView):
    model = Doctor
    template_name = "Account/detailDoctor.html"
    context_object_name = "doctor"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["liste_app"] = self.object.appointments.select_related("patient").all()
        return context


def detailDoctor(request, id):
    doctor = get_object_or_404(Doctor, pk=id)
    appointments = doctor.appointments.select_related("patient").all()
    return render(
        request,
        "Account/detail_doctor.html",
        {"doc": doctor, "liste": appointments},
    )


class MesRdvs(LoginRequiredMixin, ListView):
    context_object_name = "listerendezvous"
    template_name = "Account/RendezVousbyPatient.html"

    def get_queryset(self):
        self.patient = get_object_or_404(Patient, pk=self.kwargs["user_id"])
        if not self.request.user.is_staff and self.request.user.pk != self.patient.pk:
            raise PermissionDenied
        return (
            Appointment.objects.filter(patient=self.patient)
            .select_related("doctor")
            .order_by("appointment_date")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["patient"] = self.patient
        return context


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff


class DoctorCreateView(StaffRequiredMixin, CreateView):
    model = Doctor
    form_class = DoctorCreateForm
    template_name = "Account/form.html"
    success_url = reverse_lazy("accounts:list-doctors")
    extra_context = {"page_title": "Ajouter un médecin", "submit_label": "Ajouter"}


class DoctorUpdateView(StaffRequiredMixin, UpdateView):
    model = Doctor
    form_class = DoctorForm
    template_name = "Account/form.html"
    success_url = reverse_lazy("accounts:list-doctors")
    extra_context = {
        "page_title": "Modifier un médecin",
        "submit_label": "Enregistrer les modifications",
    }


def index(request):
    doctors = Doctor.objects.prefetch_related("specialties").order_by(
        "last_name", "first_name"
    )
    specialties = Specialty.objects.order_by("name")
    return render(
        request,
        "accueil/home.html",
        {"doctors": doctors, "specialties": specialties},
    )
