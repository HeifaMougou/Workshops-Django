"""Routes de rendez-vous; les vues de présentation sont partagées avec accueil."""

from accueil.views import (
    book_appointment,
    cancel_appointment,
    my_appointments,
)

__all__ = ("book_appointment", "my_appointments", "cancel_appointment")
