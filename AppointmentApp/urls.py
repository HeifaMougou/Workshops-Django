from django.urls import path, re_path

from . import views

app_name = "appointments"

urlpatterns = [
    path("", views.AppointmentListView.as_view(), name="list"),
    re_path(
        r"^rendez-vous/(?P<status>en-attente|confirme|annule)/$",
        views.AppointmentStatusListView.as_view(),
        name="list-by-status",
    ),
    path(
        "detail/<int:pk>/",
        views.AppointmentDetailView.as_view(),
        name="detail",
    ),
    path(
        "<int:patient_id>/",
        views.PatientAppointmentListView.as_view(),
        name="patient-appointments",
    ),
    path(
        "<int:patient_id>/nouveau/",
        views.AppointmentCreateView.as_view(),
        name="create",
    ),
    path(
        "<int:patient_id>/<int:rdv_id>/",
        views.PatientAppointmentDetailView.as_view(),
        name="patient-appointment-detail",
    ),
    path(
        "<int:patient_id>/<int:pk>/modifier/",
        views.AppointmentUpdateView.as_view(),
        name="update",
    ),
    path(
        "<int:patient_id>/<int:pk>/supprimer/",
        views.AppointmentDeleteView.as_view(),
        name="delete",
    ),
    path(
        "<int:patient_id>/<int:rdv_id>/annuler/",
        views.cancel_patient_appointment,
        name="cancel-patient-appointment",
    ),
    path("new/", views.book_appointment, name="book-appointment"),
    path("mine/", views.my_appointments, name="my-appointments"),
    path(
        "<int:appointment_id>/cancel/",
        views.cancel_appointment,
        name="cancel-appointment",
    ),
]
