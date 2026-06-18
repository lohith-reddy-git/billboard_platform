from django.urls import path
from . import views
app_name = "management"
urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("booking/<int:pk>/", views.booking_detail, name="booking_detail"),
    path("booking/<int:pk>/update/", views.update_booking_status, name="update_status"),
]
