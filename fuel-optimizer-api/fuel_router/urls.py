
from django.urls import path, include
from django.http import JsonResponse

def home(request):
    return JsonResponse({
        "message": "Fuel Optimizer API",
        "endpoints": {
            "health": "/api/health/",
            "route": "/api/route/"
        }
    })

urlpatterns = [
    path("", home),
    path("api/", include("api.urls")),
]
