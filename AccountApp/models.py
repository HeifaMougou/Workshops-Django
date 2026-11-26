from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.utils import timezone


# Téléphone : exactement 8 chiffres
phone_validator = RegexValidator(
    regex=r'^\d{8}$',
    message="Le numéro de téléphone doit contenir exactement 8 chiffres."
)

# CIN : exactement 8 chiffres
national_id_validator = RegexValidator(
    regex=r'^\d{8}$',
    message="Le numéro CIN doit contenir exactement 8 chiffres."
)

# Licence du médecin : exactement 6 chiffres
license_validator = RegexValidator(
    regex=r'^\d{6}$',
    message="Le numéro de licence doit contenir exactement 6 chiffres."
)


def validate_past_date(value):
    if value >= timezone.localdate():
        raise ValidationError(
            "La date de naissance doit être antérieure à aujourd'hui."
        )


class User(AbstractUser):
    pass


class Doctor(User):
    phone = models.CharField(
        max_length=8,
        validators=[phone_validator]
    )

    license_number = models.CharField(
        max_length=6,
        unique=True,
        null=True,
        blank=True,
        validators=[license_validator]
    )

    specialties = models.ManyToManyField(
        'Specialty',
        related_name='doctors',
        blank=True
    )

    def __str__(self):
        return f"{self.username} - Médecin"


class Patient(User):
    phone = models.CharField(
        max_length=8,
        validators=[phone_validator]
    )

    birth_date = models.DateField(
        validators=[validate_past_date]
    )

    national_id = models.CharField(
        max_length=8,
        unique=True,
        validators=[national_id_validator]
    )

    def __str__(self):
        return f"{self.username} - Patient"


class Specialty(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name