from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import Http404, HttpResponse
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from .forms import DoctorCreateForm, DoctorForm
from .models import Doctor, Specialty


def homePage(request, name):
    return HttpResponse(f"Hello, {name}!")


def listDoctors(request):
    doctors = Doctor.objects.prefetch_related("specialties").all()
    return render(
        request,
        "Account/listDoctors.html",
        {"doctors": doctors},
    )


class ListDoctorView(ListView):
    model = Doctor
    template_name = "Account/listeDoctors.html"
    context_object_name = "doctors"
    queryset = Doctor.objects.prefetch_related("specialties").all()


class DoctorDetailView(DetailView):
    model = Doctor
    template_name = "Account/doctorDetail.html"
    context_object_name = "doctor"

    def get_object(self, queryset=None):
        try:
            return super().get_object(queryset)
        except Http404:
            return None

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["list_app"] = (
            self.object.appointments.select_related("patient").all()
            if self.object
            else []
        )
        return context


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff


class DoctorCreateView(StaffRequiredMixin, CreateView):
    model = Doctor
    form_class = DoctorCreateForm
    template_name = "Account/doctor_form.html"
    success_url = reverse_lazy("accounts:list-doctors")
    extra_context = {"page_title": "Ajouter un médecin", "submit_label": "Ajouter"}


class DoctorUpdateView(StaffRequiredMixin, UpdateView):
    model = Doctor
    form_class = DoctorForm
    template_name = "Account/doctor_form.html"
    success_url = reverse_lazy("accounts:list-doctors")
    extra_context = {"page_title": "Modifier un médecin", "submit_label": "Enregistrer les modifications"}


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

