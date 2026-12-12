
from django.urls import path
from . import views

urlpatterns = [
    path("health/", views.backend_health_check, name="health-check"),
    path("upload/", views.upload_csv_files, name="upload-csv"),
]
