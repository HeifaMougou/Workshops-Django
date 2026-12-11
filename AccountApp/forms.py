from django import forms

from .models import Doctor


class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "phone",
            "license_number",
            "specialties",
        )


class DoctorCreateForm(DoctorForm):
    password1 = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput,
    )
    password2 = forms.CharField(
        label="Confirmer le mot de passe",
        widget=forms.PasswordInput,
    )

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("password1") != cleaned_data.get("password2"):
            self.add_error("password2", "Les deux mots de passe ne correspondent pas.")
        return cleaned_data

    def save(self, commit=True):
        doctor = super().save(commit=False)
        doctor.set_password(self.cleaned_data["password1"])
        if commit:
            doctor.save()
            self.save_m2m()
        return doctor
