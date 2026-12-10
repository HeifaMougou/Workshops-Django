from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand
from django.utils import timezone

from AccountApp.models import Doctor, Patient, Specialty
from AppointmentApp.models import Appointment, Status


class Command(BaseCommand):
    help = "Prépare les données et permissions de démonstration de l'étude."

    def handle(self, *args, **options):
        specialties = self._create_specialties()
        doctors = self._create_doctors(specialties)
        patients = self._create_patients()
        self._create_appointments(doctors, patients)
        group = self._configure_secretaries_group()
        secretary = self._configure_secretary(group)

        self.stdout.write(self.style.SUCCESS(
            "Données prêtes : "
            f"{Specialty.objects.count()} spécialités, "
            f"{Doctor.objects.count()} médecins, "
            f"{Patient.objects.count()} patients, "
            f"{Appointment.objects.count()} rendez-vous."
        ))
        self.stdout.write(
            f"Groupe « {group.name} » configuré; compte "
            f"{secretary.username} créé/configuré."
        )
        self.stdout.write(
            "Le compte secrétaire n'a pas de mot de passe initial. "
            "Définissez-le avec : python manage.py changepassword secretaire1"
        )

    def _create_specialties(self):
        names = (
            "Cardiologie",
            "Dermatologie",
            "Pédiatrie",
            "Neurologie",
            "Médecine générale",
        )
        return {
            name: Specialty.objects.get_or_create(name=name)[0]
            for name in names
        }

    def _create_doctors(self, specialties):
        entries = (
            ("medecin1", "Amine", "Ben Salem", "20100001", "100001", "Cardiologie"),
            ("medecin2", "Leila", "Mansour", "20100002", "100002", "Dermatologie"),
            ("medecin3", "Sami", "Trabelsi", "20100003", "100003", "Pédiatrie"),
            ("medecin4", "Nadia", "Gharbi", "20100004", "100004", "Neurologie"),
            ("medecin5", "Youssef", "Jaziri", "20100005", "100005", "Médecine générale"),
        )
        doctors = []
        for username, first, last, phone, license_number, specialty in entries:
            doctor, created = Doctor.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": first,
                    "last_name": last,
                    "email": f"{username}@example.test",
                    "phone": phone,
                    "license_number": license_number,
                },
            )
            if created:
                doctor.set_unusable_password()
                doctor.save(update_fields=("password",))
            doctor.specialties.add(specialties[specialty])
            doctors.append(doctor)
        return doctors

    def _create_patients(self):
        entries = (
            ("patient1", "Meriem", "Khaldi", "20200001", "12345670"),
            ("patient2", "Omar", "Haddad", "20200002", "12345671"),
            ("patient3", "Ines", "Saidi", "20200003", "12345672"),
            ("patient4", "Karim", "Jlassi", "20200004", "12345673"),
            ("patient5", "Sarra", "Mejri", "20200005", "12345674"),
        )
        patients = []
        for index, (username, first, last, phone, national_id) in enumerate(entries):
            patient, created = Patient.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": first,
                    "last_name": last,
                    "email": f"{username}@example.test",
                    "phone": phone,
                    "birth_date": timezone.localdate()
                    - timedelta(days=30 * 365 + index * 365),
                    "national_id": national_id,
                },
            )
            if created:
                patient.set_unusable_password()
                patient.save(update_fields=("password",))
            patients.append(patient)
        return patients

    def _create_appointments(self, doctors, patients):
        if Appointment.objects.count() >= 10:
            return
        start = timezone.now()
        for index in range(10):
            Appointment.objects.get_or_create(
                doctor=doctors[index % len(doctors)],
                appointment_date=start + timedelta(days=index + 1, hours=9),
                defaults={
                    "patient": patients[(index * 2) % len(patients)],
                    "reason": f"Consultation de démonstration {index + 1}",
                    "duration_minutes": 30,
                    "status": (
                        Status.CONFIRMED if index % 3 == 0 else Status.PENDING
                    ),
                },
            )

    def _configure_secretaries_group(self):
        group, _ = Group.objects.get_or_create(name="Secrétaires")
        required = (
            (Appointment, ("view", "add", "change")),
            (Doctor, ("view",)),
            (Patient, ("view",)),
            (Specialty, ("view",)),
        )
        permissions = []
        for model, actions in required:
            content_type = ContentType.objects.get_for_model(model)
            for action in actions:
                permissions.append(
                    Permission.objects.get(
                        content_type=content_type,
                        codename=f"{action}_{model._meta.model_name}",
                    )
                )
        group.permissions.set(permissions)
        return group

    def _configure_secretary(self, group):
        user_model = get_user_model()
        secretary, created = user_model.objects.get_or_create(
            username="secretaire1",
            defaults={
                "first_name": "Secrétaire",
                "last_name": "Cabinet",
                "email": "secretaire1@example.test",
                "is_staff": True,
                "is_superuser": False,
            },
        )
        secretary.is_staff = True
        secretary.is_superuser = False
        secretary.save(update_fields=("is_staff", "is_superuser"))
        if created:
            secretary.set_unusable_password()
            secretary.save(update_fields=("password",))
        secretary.groups.add(group)
        return secretary
