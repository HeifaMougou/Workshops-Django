from django.urls import path

from . import views

app_name = "appointments"

urlpatterns = [
    path("new/", views.book_appointment, name="book-appointment"),
    path("mine/", views.my_appointments, name="my-appointments"),
    path(
        "<int:appointment_id>/cancel/",
        views.cancel_appointment,
        name="cancel-appointment",
    ),
]
