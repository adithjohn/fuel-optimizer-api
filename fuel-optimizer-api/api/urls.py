
from django.urls import path
from .views import RoutePlannerView, HealthView

urlpatterns = [
    path("health/", HealthView.as_view()),
    path("route/", RoutePlannerView.as_view()),
]
