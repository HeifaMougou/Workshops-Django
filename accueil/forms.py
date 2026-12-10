from django import forms
from django.utils import timezone

from AppointmentApp.models import Appointment


class AppointmentBookingForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ("doctor", "appointment_date", "reason", "duration_minutes")
        widgets = {
            "appointment_date": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "reason": forms.Textarea(attrs={"rows": 4}),
        }

    def clean_appointment_date(self):
        appointment_date = self.cleaned_data["appointment_date"]
        if appointment_date <= timezone.now():
            raise forms.ValidationError(
                "Choisissez une date et une heure dans le futur."
            )
        return appointment_date
