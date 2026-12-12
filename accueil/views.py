from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from AccountApp.models import Doctor, Patient, Specialty
from AppointmentApp.models import Appointment, Status

from .forms import AppointmentBookingForm


def _patient_for_user(user):
    try:
        return user.patient
    except Patient.DoesNotExist:
        return None


def home(request):
    return render(
        request,
        "accueil/home.html",
        {
            "doctors": Doctor.objects.prefetch_related("specialties").order_by(
                "last_name", "first_name"
            ),
            "specialties": Specialty.objects.order_by("name"),
        },
    )


@login_required
def book_appointment(request):
    patient = _patient_for_user(request.user)
    if patient is None:
        messages.error(
            request,
            "La prise de rendez-vous est réservée aux comptes patients.",
        )
        return redirect("accueil:home")

    form = AppointmentBookingForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        appointment = form.save(commit=False)
        appointment.patient = patient
        appointment.save()
        messages.success(request, "Votre demande de rendez-vous est enregistrée.")
        return redirect("appointments_legacy:my-appointments")

    return render(request, "accueil/appointment_form.html", {"form": form})


@login_required
def my_appointments(request):
    patient = _patient_for_user(request.user)
    if patient is None:
        messages.error(request, "Aucun dossier patient n'est associé à ce compte.")
        return redirect("accueil:home")

    appointments = Appointment.objects.filter(patient=patient).select_related(
        "doctor"
    )
    return render(
        request,
        "accueil/my_appointments.html",
        {"appointments": appointments},
    )


@login_required
@require_POST
def cancel_appointment(request, appointment_id):
    patient = _patient_for_user(request.user)
    if patient is None:
        messages.error(request, "Aucun dossier patient n'est associé à ce compte.")
        return redirect("accueil:home")

    appointment = get_object_or_404(
        Appointment,
        pk=appointment_id,
        patient=patient,
    )
    if appointment.status != Status.CANCELLED:
        appointment.status = Status.CANCELLED
        appointment.save(update_fields=("status", "updated_at"))
        messages.success(request, "Le rendez-vous a été annulé.")
    return redirect("appointments_legacy:my-appointments")
