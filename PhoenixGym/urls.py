
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Gym application URLs MUST come before Django Admin
    path("", include("gym.urls")),

    # Django's built-in administration
    path("admin/", admin.site.urls),
]

