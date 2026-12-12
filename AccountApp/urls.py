from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("home/", views.index, name="home"),
    path("home/<str:name>/", views.homePage, name="home-page"),
    path("doctors/", views.listDoctors, name="list-doctors"),
    path("listDoctors/", views.listDoctors, name="listDoctors"),
    path(
        "doctors/class-based/",
        views.ListDoctorView.as_view(),
        name="doctors-list-view",
    ),
    path("patients/", views.ListPatientView.as_view(), name="list-patients"),
    path(
        "doctors/<int:pk>/",
        views.DoctorDetailView.as_view(),
        name="doctor-detail",
    ),
    path(
        "detailDoctor/<int:pk>/",
        views.DoctorDetailView.as_view(),
        name="detailDoctor",
    ),
    path(
        "detailsDoctor/<int:id>/",
        views.detailDoctor,
        name="details-doctor-function",
    ),
    path("addDoctor/", views.DoctorCreateView.as_view(), name="add-doctor"),
    path(
        "updateDoctor/<int:pk>/",
        views.DoctorUpdateView.as_view(),
        name="update-doctor",
    ),
    path(
        "patients/<int:user_id>/rendezvous/",
        views.MesRdvs.as_view(),
        name="listeRendezVousByPatient",
    ),
]
