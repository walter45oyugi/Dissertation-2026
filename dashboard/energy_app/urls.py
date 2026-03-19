"""URL configuration for the energy_app."""

from django.urls import path
from . import views

urlpatterns = [
    # HTML pages
    path("", views.overview_page, name="overview"),
    path("forecast/", views.forecast_page, name="forecast_page"),
    path("evaluate/", views.evaluate_page, name="evaluate_page"),

    # API endpoints
    path("api/forecast/", views.api_forecast, name="api_forecast"),
    path("api/evaluate/", views.api_evaluate, name="api_evaluate"),
]

