from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("home/", views.index, name="home"),
    path("home/<str:name>/", views.homePage, name="home-page"),
    path("doctors/", views.listDoctors, name="list-doctors"),
    path(
        "doctors/class-based/",
        views.ListDoctorView.as_view(),
        name="doctors-list-view",
    ),
    path(
        "doctors/<int:pk>/",
        views.DoctorDetailView.as_view(),
        name="doctor-detail",
    ),
    path("addDoctor/", views.DoctorCreateView.as_view(), name="add-doctor"),
    path(
        "updateDoctor/<int:pk>/",
        views.DoctorUpdateView.as_view(),
        name="update-doctor",
    ),
]
