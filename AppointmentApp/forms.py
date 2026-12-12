from django import forms

from .models import Appointment


class AppointmentCreateForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ("doctor", "appointment_date", "reason")
        widgets = {
            "appointment_date": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "reason": forms.Textarea(attrs={"rows": 4}),
        }


class AppointmentUpdateForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ("appointment_date", "reason")
        widgets = {
            "appointment_date": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "reason": forms.Textarea(attrs={"rows": 4}),
        }
