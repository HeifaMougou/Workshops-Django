from django.urls import path

from . import views

app_name = "accueil"

urlpatterns = [
    path("", views.home, name="home"),
    path("rendez-vous/nouveau/", views.book_appointment, name="book-appointment"),
    path("mes-rendez-vous/", views.my_appointments, name="my-appointments"),
    path(
        "rendez-vous/<int:appointment_id>/annuler/",
        views.cancel_appointment,
        name="cancel-appointment",
    ),
]
