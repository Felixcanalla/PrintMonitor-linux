from django.urls import path
from .views import dashboard, printer_detail

urlpatterns = [
    path("", dashboard, name="dashboard"),
    path("printer/<int:printer_id>/", printer_detail, name="printer_detail"),
]